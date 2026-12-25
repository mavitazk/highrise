#include "HighriseLight.h"
#include "HighriseHomes.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/Light.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SunPosition.h"

DEFINE_LOG_CATEGORY_STATIC(LogHighrise, Log, All);
static TAutoConsoleVariable<int32> CVarLight(TEXT("Highrise.Light"), 1, TEXT("Who does the light in the editor's Play. 1: this compiled light, in the apartment and in versions from 117 on; older ones keep the Python script they were made with. 0: always the script. 2: always this one."));
static TAutoConsoleVariable<int32> CVarSkyNow(TEXT("Highrise.Weather"), 0, TEXT("The weather: 0 clear, 1 overcast, 2 rain, 3 low clouds. Follows the panel, and can be set."));
/** The apartment itself, and every numbered version from 117 on. */
static bool IsCompiledMap(const FString& Map) { const FString N = FPaths::GetBaseFilename(Map); return Map == TEXT("/Game/Highrise") || (N.StartsWith(TEXT("v")) && FCString::Atoi(*N + 1) >= 117); }

static const TCHAR* LookNames[LookCount] = { TEXT("auto_exposure_min_brightness"), TEXT("auto_exposure_max_brightness"), TEXT("auto_exposure_bias"), TEXT("white_temp"), TEXT("white_tint"),
	TEXT("bloom_intensity"), TEXT("vignette_intensity"), TEXT("local_exposure_shadow_contrast_scale"), TEXT("local_exposure_highlight_contrast_scale") };

#define LOOK_FIELDS(X) X(MinEv, AutoExposureMinBrightness) X(MaxEv, AutoExposureMaxBrightness) X(Bias, AutoExposureBias) X(WhiteTemp, WhiteTemp) X(WhiteTint, WhiteTint) \
	X(Bloom, BloomIntensity) X(Vignette, VignetteIntensity) X(LocalShadow, LocalExposureShadowContrastScale) X(LocalHighlight, LocalExposureHighlightContrastScale)
void FLook::Read(const FPostProcessSettings& P)
{
#define X(K, F) V[K] = P.F; On[K] = P.bOverride_##F;
	LOOK_FIELDS(X)
#undef X
}
void FLook::Write(FPostProcessSettings& P) const
{
#define X(K, F) P.F = V[K]; P.bOverride_##F = On[K];
	LOOK_FIELDS(X)
#undef X
}

static float Ease(float Dt, float Speed) { return 1.f - FMath::Exp(-FMath::Min(Dt, .1f) * Speed); }
static float Smooth(float T) { return T * T * (3.f - 2.f * T); }

// ---------------------------------------------------------------- the numbers

typedef TSharedPtr<FJsonObject> FObj;
typedef TArray<TSharedPtr<FJsonValue>> FList;

static FVector Triple(const FObj& O, const TCHAR* N) { const FList& A = O->GetArrayField(N); return FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); }
static TArray<FRoomLook> RoomList(const FList& A)
{
	TArray<FRoomLook> R;
	for (const TSharedPtr<FJsonValue>& V : A)
	{
		const FList& Q = V->AsArray();
		R.Add({ Q[0]->AsString(), Q[1]->AsNumber(), Q[2]->AsNumber(), Q[3]->AsNumber(), Q[4]->AsNumber(), (float)Q[5]->AsNumber(), (float)Q[6]->AsNumber(), Q[7]->AsBool() });
	}
	return R;
}
static FAim AimOf(const FObj& O)
{
	FAim A; double V;
	for (int32 K = 0; K < LookCount; ++K) if (O->TryGetNumberField(LookNames[K], V)) A.Set((ELook)K, V);
	return A;
}

bool FLightData::Load()
{
	FString S; FObj J; FString File = FPaths::ProjectContentDir() / TEXT("Data/light.json");
#if !UE_BUILD_SHIPPING
	FParse::Value(FCommandLine::Get(), TEXT("-LightFile="), File);      // try other numbers without a new app
#endif
	if (!FFileHelper::LoadFileToString(S, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J) || !J.IsValid())
	{
		UE_LOG(LogHighrise, Error, TEXT("cannot read %s"), *File); return false;
	}
	auto N = [&](const TCHAR* K) { return (float)J->GetNumberField(K); };
	Profile = AimOf(J->GetObjectField(TEXT("PROFILE"))); Soft = AimOf(J->GetObjectField(TEXT("SOFT")));
	RainFog = N(TEXT("RAIN_FOG")); FogStart = N(TEXT("FOG_START")); FogFall = N(TEXT("FOG_FALL")); FogDay = Triple(J, TEXT("FOG_DAY")); FogNight = Triple(J, TEXT("FOG_NIGHT"));
	const FObj O = J->GetObjectField(TEXT("OVERCAST")), G = J->GetObjectField(TEXT("OVERCAST2"));
	OvercastEv = O->GetNumberField(TEXT("ev")); OvercastWhite = O->GetNumberField(TEXT("white")); OvercastMie = O->GetNumberField(TEXT("mie"));
	OvercastBottom = O->GetArrayField(TEXT("layer"))[0]->AsNumber(); OvercastHeight = O->GetArrayField(TEXT("layer"))[1]->AsNumber();
	for (const auto& P : G->GetObjectField(TEXT("scalars"))->Values) GreyScalars.Add(FName(*FString(*P.Key)), P.Value->AsNumber());
	for (const auto& P : G->GetObjectField(TEXT("vectors"))->Values) { const FList& A = P.Value->AsArray(); GreyVectors.Add(FName(*FString(*P.Key)), FLinearColor(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber(), A[3]->AsNumber())); }
	for (const auto& V : J->GetArrayField(TEXT("WEATHERS"))) { const FList& A = V->AsArray(); Weathers.Add({ A[0]->AsString(), A[1]->AsBool(), (float)A[2]->AsNumber(), (float)A[3]->AsNumber() }); }
	Steps0 = J->GetArrayField(TEXT("SKY2_STEPS"))[0]->AsNumber(); Steps1 = J->GetArrayField(TEXT("SKY2_STEPS"))[1]->AsNumber();
	Low = J->GetIntegerField(TEXT("LOW")); LowRise = N(TEXT("LOW_RISE")); LowDrop = N(TEXT("LOW_DROP"));
	for (const auto& P : J->GetObjectField(TEXT("TINT"))->Values) Tint.Add(FString(*P.Key), P.Value->AsNumber());
	for (const auto& V : J->GetArrayField(TEXT("CLEAR_BATHS"))) ClearBaths.Add(V->AsString());
	DuskSky = Triple(J, TEXT("DUSK_SKY")); NightSky = Triple(J, TEXT("NIGHT_SKY")); DayView = N(TEXT("DAY_VIEW")); NightGlow = N(TEXT("NIGHT_GLOW")); LampGlow = N(TEXT("LAMP_GLOW")); DuskGlow = N(TEXT("DUSK_GLOW"));
	ViewShade = N(TEXT("VIEW_SHADE")); Unlit = N(TEXT("UNLIT")); SoftView = N(TEXT("SOFT_VIEW")); SoftSun0 = J->GetArrayField(TEXT("SOFT_SUN"))[0]->AsNumber(); SoftSun1 = J->GetArrayField(TEXT("SOFT_SUN"))[1]->AsNumber();
	for (const auto& P : J->GetObjectField(TEXT("SOFT_ROOMS"))->Values)
	{
		const FObj R = P.Value->AsObject(); FSoftRoom S2; S2.Aim = Soft; const FAim Own = AimOf(R); S2.Sky = Triple(R, TEXT("sky"));
		for (int32 K = 0; K < LookCount; ++K) if (Own.Has[K]) S2.Aim.Set((ELook)K, Own.V[K]);
		SoftRooms.Add(FString(*P.Key), S2);
	}
	bClean = J->GetBoolField(TEXT("CLEAN_ON"));
	auto Numbers = [](const FObj& C, const TCHAR* Name, TMap<FString, float>& To) { const FObj* Own; if (C->TryGetObjectField(Name, Own)) for (const auto& V : (*Own)->Values) To.Add(FString(*V.Key), V.Value->AsNumber()); };
	auto Names = [](const FObj& C, const TCHAR* Name, TSet<FString>& To) { const FList* L; if (C->TryGetArrayField(Name, L)) for (const auto& V : *L) To.Add(V->AsString()); };
	for (const auto& P : J->GetObjectField(TEXT("CLEAN"))->Values)
	{
		auto Plain = [](const FObj& C) { FClean Q; Q.Sky = Triple(C, TEXT("sky")); Q.White = C->GetNumberField(TEXT("white")); Q.Unlit = C->GetNumberField(TEXT("unlit")); return Q; };
		auto Basic = [&Plain](const FObj& C) { FClean Q = Plain(C); const FObj* On; if (C->TryGetObjectField(TEXT("lamps_on"), On)) Q.LampsOn = MakeShared<FClean>(Plain(*On)); return Q; };
		const FObj C = P.Value->AsObject(); FClean& Q = Clean.Add(FString(*P.Key), Basic(C)); Numbers(C, TEXT("rooms"), Q.Rooms); Numbers(C, TEXT("ev"), Q.Ev); Names(C, TEXT("no_haze"), Q.NoHaze);
		const FObj* Side; if (C->TryGetObjectField(TEXT("side"), Side)) { Q.Side = MakeShared<FClean>(Basic(*Side)); Q.Side->Ev = Q.Ev; Names(*Side, TEXT("rooms"), Q.SideRooms); }
	}
	for (const auto& P : J->GetObjectField(TEXT("UNITS"))->Values)
	{
		const FObj U = P.Value->AsObject(); FUnitLook Q; Q.Key = FString(*P.Key);
		U->TryGetBoolField(TEXT("haze"), Q.bHaze); U->TryGetBoolField(TEXT("top_floor_only"), Q.bTopOnly); Names(U, TEXT("low_floor_rooms"), Q.LowRooms); Q.Rooms = RoomList(U->GetArrayField(TEXT("rooms"))); Units.Add(Q);
	}
	return true;
}

// ---------------------------------------------------------------- small helpers

double UHighriseLight::Number(const UObject* O, const TCHAR* Name) const
{
	const FProperty* P = O->GetClass()->FindPropertyByName(Name);
	if (const FNumericProperty* N = CastField<FNumericProperty>(P)) { const void* A = N->ContainerPtrToValuePtr<void>(O); return N->IsFloatingPoint() ? N->GetFloatingPointPropertyValue(A) : (double)N->GetSignedIntPropertyValue(A); }
	if (const FBoolProperty* B = CastField<FBoolProperty>(P)) return B->GetPropertyValue_InContainer(O) ? 1. : 0.;
	UE_LOG(LogHighrise, Warning, TEXT("no number %s in %s"), Name, *O->GetName()); return 0.;
}
void UHighriseLight::SetNumber(UObject* O, const TCHAR* Name, double V) const
{
	const FProperty* P = O->GetClass()->FindPropertyByName(Name);
	if (const FNumericProperty* N = CastField<FNumericProperty>(P)) { void* A = N->ContainerPtrToValuePtr<void>(O); if (N->IsFloatingPoint()) N->SetFloatingPointPropertyValue(A, V); else N->SetIntPropertyValue(A, (int64)V); }
	else if (const FBoolProperty* B = CastField<FBoolProperty>(P)) B->SetPropertyValue_InContainer(O, V != 0.);
}
FString UHighriseLight::Text(const UObject* O, const TCHAR* Name) const
{
	FString S; if (const FProperty* P = O->GetClass()->FindPropertyByName(Name)) P->ExportText_InContainer(0, S, O, nullptr, nullptr, PPF_None);
	return S;
}
void UHighriseLight::Call(UObject* O, const TCHAR* Name) const
{
	UFunction* F = O->FindFunction(Name);
	if (F && F->ParmsSize == 0) O->ProcessEvent(F, nullptr); else UE_LOG(LogHighrise, Warning, TEXT("cannot call %s"), Name);
}
float UHighriseLight::Param(const UMaterialParameterCollection* C, const TCHAR* Name) const { return UKismetMaterialLibrary::GetScalarParameterValue(GetWorld(), const_cast<UMaterialParameterCollection*>(C), Name); }
void UHighriseLight::SetParam(UMaterialParameterCollection* C, const TCHAR* Name, float V) const { UKismetMaterialLibrary::SetScalarParameterValue(GetWorld(), C, Name, V); }
FVector UHighriseLight::Camera() const { const APlayerCameraManager* M = UGameplayStatics::GetPlayerCameraManager(GetWorld(), 0); return M ? M->GetCameraLocation() : FVector::ZeroVector; }
float UHighriseLight::Elevation() const { return -FMath::RadiansToDegrees(FMath::Asin(FMath::Sin(FMath::DegreesToRadians(Beam.Pitch)))); }

const FUnitLook* UHighriseLight::LookOf(const FString& Key) const { return D.Units.FindByPredicate([&](const FUnitLook& U) { return U.Key == Key; }); }
FSpot UHighriseLight::Here() const
{
	const FVector P = Camera(); const FHome* H = GetWorld()->GetSubsystem<UHighriseHomes>()->At(P); FSpot S; if (!H || !(S.U = LookOf(H->Key))) return S;
	S.Q = P - H->Origin; const TArray<FRoomLook>& R = S.U->Rooms;
	for (int32 I = R.Num() - 1; I >= 0 && !S.R; --I) if (R[I].Has(S.Q)) S.R = &R[I];
	return S;
}

bool UHighriseLight::Lit(const FSpot& S) const
{
	if (!S.U) return true;                                      // lamps of the other units are switched off by distance
	for (const TWeakObjectPtr<ULightComponent>& L : S.U->Cans) if (L.IsValid() && L->IsVisible()) return true;
	return S.U->Cans.Num() == 0;
}

// ---------------------------------------------------------------- start

bool UHighriseLight::Start()
{
	UWorld* W = GetWorld();
	if (!UGameplayStatics::GetPlayerPawn(W, 0)) return false;
	TArray<UUserWidget*> Found; UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, Found, UUserWidget::StaticClass(), false);
	for (UUserWidget* X : Found) if (X->GetClass()->GetName() == TEXT("WBP_ControlPanel_C")) Panel = X;
	if (!Panel) return false;
	bBroken = true;                                            // until everything below is found
	if (!D.Load()) return false;
	auto Tagged = [W](const FName Tag) { TArray<TWeakObjectPtr<ULightComponent>> R; for (TActorIterator<ALight> I(W); I; ++I) if (I->ActorHasTag(TEXT("CanLight")) && I->ActorHasTag(Tag)) R.Add(I->GetLightComponent()); return R; };
	for (TActorIterator<AActor> I(W); I; ++I)
	{
		const FString C = I->GetClass()->GetName();
		if (C == TEXT("SunSky_C")) Sun = *I; else if (C == TEXT("BP_TimeOfDay_C")) Clock = *I;
	}
	for (TActorIterator<APostProcessVolume> I(W); I; ++I) if (I->bUnbound && I->Priority == 0.f) Volume = *I;
	for (TActorIterator<AExponentialHeightFog> I(W); I; ++I) Mist = I->GetComponent();
	for (TActorIterator<AStaticMeshActor> I(W); I; ++I)
	{
		UStaticMeshComponent* M = I->GetStaticMeshComponent(); const UMaterialInterface* A = M && M->GetNumMaterials() ? M->GetMaterial(0) : nullptr; if (!A) continue;
		if (A->GetName() == TEXT("M_View_Shade")) Shades.Add(M->CreateDynamicMaterialInstance(0));
		else if (A->GetName() == TEXT("M_Ext_Cloud")) { Puffs = *I; Puff = M->CreateDynamicMaterialInstance(0); }
	}
	Lights = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Building/MPC_Lights.MPC_Lights"));
	Ext = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/U02Study/Ext/MPC_Ext.MPC_Ext"));
	Theme = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/U02Study/Theme/MPC_Theme.MPC_Theme"));
	if (Sun)
	{
		Light = Sun->FindComponentByClass<UDirectionalLightComponent>(); Cloud = Sun->FindComponentByClass<UVolumetricCloudComponent>();
		Air = Sun->FindComponentByClass<USkyAtmosphereComponent>(); SkyLight = Sun->FindComponentByClass<USkyLightComponent>();
	}
	int32 Cans = 0;
	for (const FHome& H : W->GetSubsystem<UHighriseHomes>()->All()) if (FUnitLook* U = const_cast<FUnitLook*>(LookOf(H.Key))) { U->Cans = Tagged(H.Tag); Cans += U->Cans.Num(); }
	UE_LOG(LogHighrise, Log, TEXT("light: %d units, %d view planes, %d ceiling lamps, low cloud %d"), D.Units.Num(), Shades.Num(), Cans, Puff ? 1 : 0);
	if (!Sun || !Clock || !Volume || !Light || !Cloud || !Air || !SkyLight || !Mist || !Lights || !Ext || !Theme)
	{
		UE_LOG(LogHighrise, Error, TEXT("light: a part is missing (sun %d clock %d volume %d sun parts %d%d%d%d haze %d collections %d%d%d)"), !!Sun, !!Clock, !!Volume, !!Light, !!Cloud, !!Air, !!SkyLight, !!Mist, !!Lights, !!Ext, !!Theme); return false;
	}
	ClearCloud = Cloud->Material.LoadSynchronous(); ClearBottom = Cloud->LayerBottomAltitude; ClearHeight = Cloud->LayerHeight; ClearMie = Air->MieScatteringScale; bClearShadow = Light->bCastCloudShadows;
	{ const FColor C = SkyLight->LightColor; SkyBase = FVector(FMath::Pow(C.R / 255., 2.2), FMath::Pow(C.G / 255., 2.2), FMath::Pow(C.B / 255., 2.2)); }
	MistFull = MistNow = Mist->FogDensity; MistStart = Mist->StartDistance; MistFall = Mist->FogHeightFalloff; bVolumetric = Mist->bEnableVolumetricFog; MistColor = Mist->FogInscatteringLuminance; MistSky = Mist->SkyAtmosphereAmbientContributionColorScale;
	Grey = UMaterialInstanceDynamic::Create(ClearCloud, this);
	for (const auto& P : D.GreyScalars) Grey->SetScalarParameterValue(P.Key, P.Value);
	for (const auto& P : D.GreyVectors) Grey->SetVectorParameterValue(P.Key, P.Value);
	Cloud->SetViewSampleCountScale(D.Steps0);
	bBroken = false;
	return true;
}

void UHighriseLight::Tick(float Dt)
{
	Super::Tick(Dt);
	UWorld* W = GetWorld();
	if (!W || bBroken || (W->WorldType == EWorldType::PIE && !CVarLight.GetValueOnGameThread())) return;
	if (!bReady)
	{
		if (!IsCompiledMap(UWorld::RemovePIEPrefix(W->GetOutermost()->GetName())) && CVarLight.GetValueOnGameThread() < 2) { bBroken = true; return; }
		if (!(bReady = Start())) return;
		CVarSkyNow->Set(0, ECVF_SetByConsole);
	}
	Dt = W->DeltaRealTimeSeconds;
	if (const int32 Asked = CVarSkyNow.GetValueOnGameThread(); Asked != Sky) SetSky(Asked);
	Refresh(); CleanSky(Dt); Follow(Dt); SoftLight(Dt); EaseMist(Dt); ShadeView(); Evening(); LowClouds(Dt);
}

// ---------------------------------------------------------------- weather

FString UHighriseLight::SetSky(int32 I)
{
	if (!bReady) return FString();
	Sky = ((I % D.Weathers.Num()) + D.Weathers.Num()) % D.Weathers.Num();
	const FWeather& X = D.Weathers[Sky]; Murk = X.Murk; CVarSkyNow->Set(Sky, ECVF_SetByConsole);
	if (X.bGrey != bOvercast) { bOvercast = X.bGrey; ApplySky(); if (bFixed) Expose(Volume->Settings); }
	Cloud->SetVisibility(Sky != D.Low);                        // the low layer brings its own thin high cloud
	SetParam(Ext, TEXT("Wet"), X.Wet); SetParam(Ext, TEXT("Spare"), X.bGrey ? 1.f : 0.f);      // no sun glints on the water in grey weather
	FogLook();
	return X.Name;
}
void UHighriseLight::ApplySky()
{
	const bool bShadow = bOvercast || bClearShadow;
	if (Light->bCastCloudShadows != bShadow) { Light->bCastCloudShadows = bShadow; Light->MarkRenderStateDirty(); }
	Cloud->SetMaterial(bOvercast ? (UMaterialInterface*)Grey : (UMaterialInterface*)ClearCloud);
	Cloud->SetLayerBottomAltitude(bOvercast ? D.OvercastBottom : ClearBottom); Cloud->SetLayerHeight(bOvercast ? D.OvercastHeight : ClearHeight);
	Cloud->SetViewSampleCountScale(bOvercast ? D.Steps1 : D.Steps0);
	Air->SetMieScatteringScale(bOvercast ? D.OvercastMie : ClearMie);
}
void UHighriseLight::LowClouds(float Dt)
{
	if (!Puff) return;
	const float Want = Sky == D.Low ? 1.f : 0.f; if (Want == Rise) return;
	Rise = FMath::Clamp(Rise + FMath::Min(Dt, .1f) / D.LowRise * (Want ? 1.f : -1.6f), 0.f, 1.f); const float K = Smooth(Rise);
	Puff->SetScalarParameterValue(TEXT("Lift"), -D.LowDrop * (1 - K)); Puff->SetScalarParameterValue(TEXT("Amount"), FMath::Min(1.f, K * 2.5f)); Puffs->SetActorHiddenInGame(Rise <= 0);
}
void UHighriseLight::FogLook()
{
	// Rain: outside only, reaching higher, and warm with city light after dark. Other weather gets the usual haze.
	const bool bThick = Murk != 1.f; auto Mix = [this](double A) { return (float)(A + (1 - A) * Eve); };
	Mist->SetStartDistance(bThick ? D.FogStart : MistStart); Mist->SetFogHeightFalloff(bThick ? MistFall * D.FogFall : MistFall); Mist->SetVolumetricFog(bVolumetric && !bThick && !bMistOff);
	Mist->SetFogInscatteringColor(bThick ? FLinearColor(D.FogNight.X * CityFog, D.FogNight.Y * CityFog, D.FogNight.Z * CityFog, 1.f) : MistColor);
	Mist->SetSkyAtmosphereAmbientContributionColorScale(bThick ? FLinearColor(Mix(D.FogDay.X), Mix(D.FogDay.Y), Mix(D.FogDay.Z), 1.f) : MistSky);
}

// ---------------------------------------------------------------- brightness of the rooms

void UHighriseLight::Expose(FPostProcessSettings& P)
{
	FLook L; L.Read(P);
	for (int32 K = 0; K < LookCount; ++K) if (D.Profile.Has[K]) { L.V[K] = D.Profile.V[K]; L.On[K] = true; }
	if (bOvercast) { L.V[MinEv] = L.V[MaxEv] = D.OvercastEv; L.V[WhiteTemp] = D.OvercastWhite; }
	L.Write(P); Look[0] = L.V[MinEv]; Look[1] = L.V[WhiteTemp]; Look[2] = 0.f;
}
static bool IsU02(const FSpot& S) { return S.U && S.U->Key == TEXT("U02"); }
void UHighriseLight::Follow(float Dt)
{
	if (!bFixed) return;
	const FSpot S = Here(); const FRoomLook* R = S.R; const float Day = D.Profile.V[MinEv], Ev = bOvercast ? D.OvercastEv : Day, White = bOvercast ? D.OvercastWhite : D.Profile.V[WhiteTemp];
	float Want[3] = { Ev, White, 0.f };
	if (R)
	{
		Want[0] = R->bWeather ? R->Ev - (Day - Ev) * .6f : R->Ev; Want[1] = R->bWeather || Lit(S) ? R->White : D.Unlit;
		if (IsU02(S)) for (const FRoomLook& X : S.U->Rooms) if (const float* T = X.Has(S.Q) ? D.Tint.Find(X.Name) : nullptr) { Want[2] = *T; break; }      // also in the closet, which overlaps the bedroom
	}
	if (const FClean* C = CleanAt(S))
	{
		Want[0] += FMath::Log2(.2126 * CleanNow.X + .7152 * CleanNow.Y + .0722 * CleanNow.Z);      // as bright as before
		const float* Own = R ? C->Rooms.Find(R->Name) : nullptr; Want[1] = Own ? *Own : Want[1] == D.Unlit ? C->Unlit : C->White > 0 ? C->White : Want[1];
		if (const float* Longer = R ? C->Ev.Find(R->Name) : nullptr) Want[0] += *Longer;
	}
	if (FMath::Abs(Want[0] - Look[0]) < .01f && FMath::Abs(Want[1] - Look[1]) < 5 && FMath::Abs(Want[2] - Look[2]) < .002f) return;
	const float K = Ease(Dt, 2.2f); for (int32 I = 0; I < 3; ++I) Look[I] += (Want[I] - Look[I]) * K;
	if (FMath::Abs(Want[0] - Look[0]) < .01f) for (int32 I = 0; I < 3; ++I) Look[I] = Want[I];
	FPostProcessSettings& V = Volume->Settings; V.AutoExposureMinBrightness = V.AutoExposureMaxBrightness = Look[0]; V.WhiteTemp = Look[1]; V.WhiteTint = Look[2];
}
void UHighriseLight::SoftLight(float Dt)
{
	// Eases the soft cloudy light in while the camera is in U02's bedroom or office in grey weather by day, and out again. What it changes is put back exactly.
	if (!bBeam) return;
	const float Up = Smooth(FMath::Clamp((Elevation() - D.SoftSun0) / (D.SoftSun1 - D.SoftSun0), 0.f, 1.f)); const FSpot S = Here();
	const FSoftRoom* Room = bOvercast && IsU02(S) && S.R ? D.SoftRooms.Find(S.R->Name) : nullptr; const float Want = Room ? Up : 0.f;
	if (Want == Soft && !bSoftPut) return;
	const float E = Ease(Dt, 2.2f); Soft += (Want - Soft) * E;
	if (Room && (!bSoftPut || !bSoftAim)) { SoftAim = *Room; bSoftAim = true; }
	else if (Room) { for (int32 K = 0; K < LookCount; ++K) SoftAim.Aim.V[K] += (Room->Aim.V[K] - SoftAim.Aim.V[K]) * E; SoftAim.Sky += (Room->Sky - SoftAim.Sky) * E; }      // straight from one room to the other: glide
	if (!bSoftAim) return;
	if (FMath::Abs(Want - Soft) < .004f) Soft = Want;
	FLook Now; Now.Read(Volume->Settings);
	if (!bSoftPut) { SoftBase = Now; bSoftColor = false; }
	else for (int32 K = 0; K < LookCount; ++K) if (Now.V[K] != SoftPut.V[K] || Now.On[K] != SoftPut.On[K]) { SoftBase.V[K] = Now.V[K]; SoftBase.On[K] = Now.On[K]; }      // somebody else wrote a new value: that is the new base
	FLook Put = SoftBase;
	if (Soft > 0) for (int32 K = 0; K < LookCount; ++K) if (SoftAim.Aim.Has[K]) { Put.V[K] = SoftBase.V[K] + (SoftAim.Aim.V[K] - SoftBase.V[K]) * Soft; Put.On[K] = true; }
	Put.Write(Volume->Settings);
	PutSky();
	SoftPut = Put; bSoftPut = !(Soft == 0.f && Want == 0.f);
}
void UHighriseLight::PutSky()
{
	const FVector C = SkyBase * CleanNow * (FVector::OneVector + (SoftAim.Sky - FVector::OneVector) * Soft);
	if (!bSoftColor || !C.Equals(SoftColor, .0001)) { SoftColor = C; bSoftColor = true; SkyLight->SetLightColor(FLinearColor(C.X, C.Y, C.Z, 1.f)); }
}
const FClean* UHighriseLight::CleanAt(const FSpot& S)
{
	if (!D.bClean || !S.U || (S.U->bHaze && !S.R)) return nullptr;
	const FClean* C = D.Clean.Find(S.U->Key); if (!C) return nullptr;
	if (C->Side && S.R && C->SideRooms.Contains(S.R->Name)) C = C->Side.Get();
	return Lit(S) ? C->LampsOn.Get() : C;
}
void UHighriseLight::CleanSky(float Dt)
{
	// Units that only get light from the blue sky, no sun, look blue as soon as the lamps are off. Part of the blue goes out of the sky light there, by day. The view itself is not coloured.
	if (!bBeam) return;
	const float Up = Smooth(FMath::Clamp((Elevation() - D.SoftSun0) / (D.SoftSun1 - D.SoftSun0), 0.f, 1.f)); const FClean* C = Up > 0 ? CleanAt(Here()) : nullptr;
	const FVector Want = C ? FVector::OneVector + (C->Sky - FVector::OneVector) * Up : FVector::OneVector; if (Want == CleanNow && bSoftColor) return;
	CleanNow = (Want - CleanNow).GetAbsMax() < .002 ? Want : CleanNow + (Want - CleanNow) * Ease(Dt, 2.2f); PutSky();
}
void UHighriseLight::SoftUndo()
{
	// The plain values come back for a moment, so the fixed look does not store the soft light as its own; SoftLight carries on from where it was.
	if (!bSoftPut) return;
	FLook Now; Now.Read(Volume->Settings);
	for (int32 K = 0; K < LookCount; ++K) { if (Now.V[K] == SoftPut.V[K]) Now.V[K] = SoftBase.V[K]; if (Now.On[K] == SoftPut.On[K]) Now.On[K] = SoftBase.On[K]; }
	Now.Write(Volume->Settings); bSoftPut = false;
}

// ---------------------------------------------------------------- haze and view

void UHighriseLight::ClearMist()
{
	// The outdoor haze tints the lamp-lit rooms blue: left out inside every unit but U02 and 03 (haze in light.json) while the fixed look is on. Bathrooms also lose the distant haze, which their mirrors pick up.
	const FSpot S = Here(); bool bOff = bFixed && S.U && !S.U->bHaze;
	const FClean* Dark = bFixed && !bOff ? CleanAt(S) : nullptr; bOff |= Dark != nullptr;      // 03 with the lamps off
	if (bOff != bMistOff) { Mist->SetVolumetricFog(bVolumetric && !bOff && Murk == 1.f); bMistOff = bOff; }
	bOff = bOff && S.R && (Dark ? Dark->NoHaze.Contains(S.R->Name) : S.R->Name.StartsWith(TEXT("bath")) || S.R->Name.StartsWith(TEXT("powder")));
	if (bOff != bFogOff) { Mist->SetVisibility(!bOff); bFogOff = bOff; }
}
void UHighriseLight::EaseMist(float Dt)
{
	// The haze fades out in the bathrooms of U02 and 03, and back in on the way out.
	float Want = MistFull * Murk;
	if (bFixed) { const FSpot S = Here(); if (S.R && S.U->bHaze && D.ClearBaths.Contains(S.R->Name)) Want = 0.f; }
	if (Want == MistNow) return;
	MistNow += (Want - MistNow) * Ease(Dt, 5.f); if (FMath::Abs(Want - MistNow) < .0004f) MistNow = Want;
	Mist->SetFogDensity(MistNow);
}
void UHighriseLight::ShadeView()
{
	// Rooms with a brighter exposure would wash the city out: take the same amount off the view. At other hours the view goes down with the height of the sun; 1 (no change) after sunset.
	float Want; const float Day = D.Profile.V[MinEv];
	if (bFixed) Want = FMath::Min(1.f, FMath::Pow(2.f, (Look[0] - (bOvercast ? D.OvercastEv : Day)) * D.ViewShade));
	else if (!bBeam) return;
	else
	{
		const float Up = FMath::Sin(FMath::DegreesToRadians(Elevation())); Want = Up <= .0005f ? 1.f : FMath::Clamp(D.DayView * FMath::Sqrt(.232f / Up), .13f, 1.f);
		if (bOvercast) Want = FMath::Min(1.f, Want * FMath::Pow(2.f, Day - D.OvercastEv));
	}
	Want += (D.SoftView - Want) * Soft;
	if (FMath::Abs(Want - Through) < .0005f) return;
	Through = Want; for (UMaterialInstanceDynamic* M : Shades) M->SetScalarParameterValue(TEXT("Through"), Want);
}
void UHighriseLight::Evening()
{
	// After sunset Unreal's sky turns violet under the warm night white balance. This brings it back to the slate blue of a real dusk. Sky only.
	if (!bBeam) return;
	const float Up = Elevation(), T = Smooth(FMath::Clamp((2.f - Up) / 5.f, 0.f, 1.f)), K = FMath::Clamp((Up + 9.f) / 5.f, 0.f, 1.f), Lamps = FMath::Clamp(Param(Lights, TEXT("LightLevel")), 0.f, 1.f);
	const float G = D.DuskGlow * K + (D.NightGlow + (D.LampGlow - D.NightGlow) * Lamps) * (1 - K);      // the city lights keep up with the still-bright sky, and stay visible past lit lamps
	if (FMath::Abs(T - Eve) < .004f && FMath::Abs(G - Glow) < .02f) return;
	Glow = G; SetParam(Ext, TEXT("Glow"), 1.f + G);
	const float N = T * (.15f + .85f * (1 - K)); const bool bFog = Murk != 1.f && FMath::Max(FMath::Abs(T - Eve), FMath::Abs(N - CityFog)) > .002f;
	Eve = T; CityFog = N; if (bFog) FogLook();
	const FVector S = FVector::OneVector + (D.NightSky + (D.DuskSky - D.NightSky) * K - FVector::OneVector) * T; Air->SetSkyLuminanceFactor(FLinearColor(S.X, S.Y, S.Z, 1.f));
}

// ---------------------------------------------------------------- sun and floor

void UHighriseLight::Finish(int32 Floor)
{
	const float Want = Floor % 2; if (Want == Themed) return;      // cabinets and floor follow the floor number
	SetParam(Theme, TEXT("Light"), Want); Themed = Want;
}
void UHighriseLight::TurnSun() { if (Light->GetComponentQuat().AngularDistance(Beam.Quaternion()) > 1e-5) Light->SetWorldRotation(Beam); }

/** The look made for 21 December, 14:00 to 14:30, on or off. */
void UHighriseLight::Switch(int32 Month, int32 Day, double Hour, int32 Floor, const FString& Unit)
{
	bool bWant = false, bRoom = false;
	if (Month == 12 && Day == 21 && Hour >= 14 && Hour <= 14.5)
	{
		const FHome* Home = GetWorld()->GetSubsystem<UHighriseHomes>()->Named(Unit, Floor); const FUnitLook* U = Home ? LookOf(Home->Key) : nullptr;
		if (U && U->bTopOnly && Floor != Home->High) { const FSpot S = Here(); bWant = bRoom = S.R && S.U == U && U->LowRooms.Contains(S.R->Name); } else bWant = U != nullptr;
	}
	if (bWant == bFixed) return;
	SoftUndo();
	if (bWant) { Original.Read(Volume->Settings); Expose(Volume->Settings); } else Original.Write(Volume->Settings);
	if (bRoom) { FPostProcessSettings& V = Volume->Settings; Look[0] = V.AutoExposureMinBrightness = V.AutoExposureMaxBrightness = 9.5f; Look[1] = V.WhiteTemp = Original.V[WhiteTemp]; }      // coming from a room without this look: glide from about what the eye was used to
	bFixed = bWant;
}
void UHighriseLight::Refresh()
{
	ClearMist();
	const int32 M = Number(Sun, TEXT("Month")), Day = Number(Sun, TEXT("Day")), Floor = Number(Clock, TEXT("Floor")); const double H = Number(Sun, TEXT("SolarTime")); const FString Unit = Text(Panel, TEXT("CurUnit"));
	Finish(Floor);
	if (LastState[0] == M && LastState[1] == Day && LastState[2] == H && LastState[3] == Floor && LastUnit == Unit) { TurnSun(); Switch(M, Day, H, Floor, Unit); return; }      // BP_TimeOfDay can still move the sun a moment later
	auto Stamp = [](int32 Mo, int32 Da, double Ho) { return Mo * 10000. + Da * 100. + Ho; }; const double Now = Stamp(M, Day, H);
	const bool bDst = Now >= Stamp(3, 8, 2) && Now < Stamp(11, 1, 2);      // Seattle civil time, 2026
	SetNumber(Sun, TEXT("DSTStartDay"), 8); SetNumber(Sun, TEXT("DSTEndDay"), 1); SetNumber(Sun, TEXT("UseDaylightSavingTime"), bDst);
	Call(Sun, TEXT("UpdateSun")); Call(Panel, TEXT("UpdateSunTimes"));
	const int32 Sec = ((FMath::RoundToInt32(H * 3600) % 86400) + 86400) % 86400; FSunPositionData S;      // the year of SunSky cannot be changed on a placed one: its beam is set here
	USunPositionFunctionLibrary::GetSunPosition(Number(Sun, TEXT("Latitude")), Number(Sun, TEXT("Longitude")), Number(Sun, TEXT("TimeZone")), bDst, 2026, M, Day, Sec / 3600, Sec / 60 % 60, Sec % 60, S);
	Beam = FRotator(180. - S.CorrectedElevation, S.Azimuth + Number(Sun, TEXT("NorthOffset")) - 180., 180.); bBeam = true; TurnSun();
	Switch(M, Day, H, Floor, Unit); bSoftColor = bSoftColor && Soft == 0.f && CleanNow == FVector::OneVector;      // the sun may have tinted its sky again
	LastState[0] = M; LastState[1] = Day; LastState[2] = H; LastState[3] = Floor; LastUnit = Unit;
	UE_LOG(LogHighrise, Verbose, TEXT("light: %d-%d %.3f '%s' floor %d fixed %d"), M, Day, H, *Unit, Floor, bFixed);
}
