// Test commands. They are not in the finished app (Shipping).
#include "HighriseLight.h"
#include "HighrisePanel.h"
#include "HighriseHomes.h"
#if !UE_BUILD_SHIPPING
#include "Framework/Application/SlateApplication.h"
#include "Engine/GameViewportClient.h"
#include "InputCoreTypes.h"
#include "Widgets/SWindow.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDeviceNull.h"

DEFINE_LOG_CATEGORY_STATIC(LogHighriseCheck, Log, All);
static TAutoConsoleVariable<int32> CVarSky(TEXT("Highrise.CheckSky"), 0, TEXT("The weather Highrise.Check wants; ../../Source/Tools/app/light.py passes it on to the Python light."));

static UWorld* PlayWorld() { for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.World() && (C.WorldType == EWorldType::Game || C.WorldType == EWorldType::PIE)) return C.World(); return nullptr; }
static UUserWidget* FindPanel(UWorld* W)
{
	TArray<UUserWidget*> F; UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, F, UUserWidget::StaticClass(), false);
	for (UUserWidget* X : F) if (X->GetClass()->GetName() == TEXT("WBP_ControlPanel_C")) return X;
	return nullptr;
}
static AActor* FindActor(UWorld* W, const TCHAR* Class) { for (TActorIterator<AActor> I(W); I; ++I) if (I->GetClass()->GetName() == Class) return *I; return nullptr; }
static void Click(UWorld* W, const FString& Name)
{
	UUserWidget* P = FindPanel(W); if (!P) return;
	if (Name.StartsWith(TEXT("Q"))) if (UHighrisePanel* Q = W->GetSubsystem<UHighrisePanel>()) { Q->Quality(Name == TEXT("QHigh") ? 0 : Name == TEXT("QLow") ? 2 : 1); return; }
	const FString Want = FString::Printf(TEXT("BndEvt__WBP_ControlPanel_B_%s_K2Node"), *Name);
	for (TFieldIterator<UFunction> F(P->GetClass()); F; ++F) if (F->GetName().StartsWith(Want)) { P->ProcessEvent(*F, nullptr); return; }
	UE_LOG(LogHighriseCheck, Error, TEXT("no button %s"), *Name);
}
static void Ask(AActor* A, const FString& Words) { FOutputDeviceNull Out; A->CallFunctionByNameWithArguments(*Words, Out, nullptr, true); }
static void Weather(UWorld* W, int32 I) { CVarSky->Set(I, ECVF_SetByConsole); if (UHighriseLight* L = W->GetSubsystem<UHighriseLight>()) L->SetSky(I); }
static double Value(const UObject* O, const TCHAR* Name)
{
	const FNumericProperty* N = CastField<FNumericProperty>(O->GetClass()->FindPropertyByName(Name)); if (!N) return -1; const void* A = N->ContainerPtrToValuePtr<void>(O);
	return N->IsFloatingPoint() ? N->GetFloatingPointPropertyValue(A) : (double)N->GetSignedIntPropertyValue(A);
}
static void Place(UWorld* W, const FVector& At, double Yaw, double Pitch)
{
	static double Eye = 0; static TWeakObjectPtr<APawn> Known; APlayerController* C = W->GetFirstPlayerController(); APawn* P = C->GetPawn();
	if (Known != P) { Known = P; Eye = C->PlayerCameraManager->GetCameraLocation().Z - P->GetActorLocation().Z; P->SetActorEnableCollision(false); C->ConsoleCommand(TEXT("ghost")); }
	P->SetActorLocation(At - FVector(0, 0, Eye), false, nullptr, ETeleportType::TeleportPhysics); C->SetControlRotation(FRotator(Pitch, Yaw, 0));
}

/** Everything the light sets, read from the scene itself, so it does not matter who set it. */
static FString Report(UWorld* W)
{
	FString S; auto N = [&S](const TCHAR* K, double V) { S += FString::Printf(TEXT(";%s=%.5g"), K, V); }; auto C3 = [&](const TCHAR* K, const FLinearColor& C) { S += FString::Printf(TEXT(";%s=%.4g,%.4g,%.4g"), K, C.R, C.G, C.B); };
	for (TActorIterator<APostProcessVolume> I(W); I; ++I) if (I->bUnbound && I->Priority == 0.f) { FLook L; L.Read(I->Settings); for (int32 K = 0; K < LookCount; ++K) { N(*FString::Printf(TEXT("look%d"), K), L.V[K]); N(*FString::Printf(TEXT("on%d"), K), L.On[K]); } }
	for (TActorIterator<AExponentialHeightFog> I(W); I; ++I)
	{
		const UExponentialHeightFogComponent* M = I->GetComponent(); N(TEXT("haze"), M->FogDensity); N(TEXT("hazestart"), M->StartDistance); N(TEXT("hazefall"), M->FogHeightFalloff); N(TEXT("volumetric"), M->bEnableVolumetricFog); N(TEXT("hazeon"), M->IsVisible());
		C3(TEXT("hazecolor"), M->FogInscatteringLuminance); C3(TEXT("hazesky"), M->SkyAtmosphereAmbientContributionColorScale);
	}
	if (AActor* A = FindActor(W, TEXT("SunSky_C")))
	{
		const UVolumetricCloudComponent* C = A->FindComponentByClass<UVolumetricCloudComponent>(); const USkyAtmosphereComponent* Y = A->FindComponentByClass<USkyAtmosphereComponent>(); const UDirectionalLightComponent* L = A->FindComponentByClass<UDirectionalLightComponent>();
		N(TEXT("cloudon"), C->IsVisible()); N(TEXT("cloudgrey"), Cast<UMaterialInstanceDynamic>(C->Material.Get()) != nullptr); N(TEXT("cloudbottom"), C->LayerBottomAltitude); N(TEXT("cloudheight"), C->LayerHeight); N(TEXT("cloudsteps"), C->ViewSampleCountScale);
		N(TEXT("mie"), Y->MieScatteringScale); C3(TEXT("skycolor"), Y->SkyLuminanceFactor); const FVector F = L->GetForwardVector(); S += FString::Printf(TEXT(";sun=%.5f,%.5f,%.5f"), F.X, F.Y, F.Z); N(TEXT("cloudshadow"), L->bCastCloudShadows);
		const FColor K = A->FindComponentByClass<USkyLightComponent>()->LightColor; S += FString::Printf(TEXT(";skylight=%d,%d,%d"), K.R, K.G, K.B); N(TEXT("month"), Value(A, TEXT("Month"))); N(TEXT("day"), Value(A, TEXT("Day"))); N(TEXT("hour"), Value(A, TEXT("SolarTime")));
	}
	auto P = [&](const TCHAR* Path, const TCHAR* K) { if (UMaterialParameterCollection* M = LoadObject<UMaterialParameterCollection>(nullptr, Path)) N(K, UKismetMaterialLibrary::GetScalarParameterValue(W, M, K)); };
	const TCHAR* E = TEXT("/Game/U02Study/Ext/MPC_Ext.MPC_Ext"); P(E, TEXT("Glow")); P(E, TEXT("Wet")); P(E, TEXT("Spare")); P(TEXT("/Game/U02Study/Theme/MPC_Theme.MPC_Theme"), TEXT("Light")); P(TEXT("/Game/Building/MPC_Lights.MPC_Lights"), TEXT("LightLevel"));
	double Least = 9, Most = -9;
	for (TActorIterator<AStaticMeshActor> I(W); I; ++I)
	{
		UMaterialInterface* M = I->GetStaticMeshComponent()->GetMaterial(0); const FString B = M ? M->GetBaseMaterial()->GetName() : FString(); float V = 0;
		if (B == TEXT("M_View_Shade") && M->GetScalarParameterValue(FName("Through"), V)) { Least = FMath::Min<double>(Least, V); Most = FMath::Max<double>(Most, V); }
		if (B == TEXT("M_Ext_Cloud")) { N(TEXT("lowhidden"), I->IsHidden()); if (M->GetScalarParameterValue(FName("Lift"), V)) N(TEXT("lowlift"), V); if (M->GetScalarParameterValue(FName("Amount"), V)) N(TEXT("lowamount"), V); }
	}
	N(TEXT("viewleast"), Least); N(TEXT("viewmost"), Most); if (AActor* A = FindActor(W, TEXT("BP_TimeOfDay_C"))) N(TEXT("floor"), Value(A, TEXT("Floor")));
	return S;
}

struct FCase { FString Name, Unit; int32 Floor; int32 Day; double Hour; int32 Sky; bool bLamps; FVector At; };

/** Visits every room of the eleven furnished units (the numbered homes use the same code and would triple the time), many hours and all weather, waits until nothing changes any more, and writes one line for each. */
struct FCheckRun
{
	TArray<FCase> Cases; int32 I = 0, Step = 0, Wait = 0, Same = 0; bool bApplied = false, bQuit = false; FString File, Out, Last; FCase Now{ TEXT(""), TEXT(""), 0, 0, -1, -1, false, FVector::ZeroVector };
	void Fill()
	{
		FLightData D; D.Load(); const FVector Living(600, -120, 3206); UHighriseHomes* Homes = PlayWorld()->GetSubsystem<UHighriseHomes>();
		auto Rooms = [&](const FString& Key, const TCHAR* Name)
		{
			const FHome* H = Homes->Find(Key); const FUnitLook* U = D.Units.FindByPredicate([&](const FUnitLook& X) { return X.Key == Key; }); if (!H || !U) return;
			const FString Unit = Name, Button = H->Tag.ToString().Mid(2); const int32 Floor = H->High; const TArray<FRoomLook>& R = U->Rooms;
			for (int32 Mode = 0; Mode < 3; ++Mode) for (const FRoomLook& Q : R)
				Cases.Add({ Unit + TEXT(" ") + Q.Name + (Mode == 0 ? TEXT(" clear lamps on") : Mode == 1 ? TEXT(" clear lamps off") : TEXT(" overcast")), Button, Floor, 355, 14.19, Mode == 2 ? 1 : 0, Mode == 0, H->Origin + FVector((Q.X0 + Q.X1) / 2, (Q.Y0 + Q.Y1) / 2, H->Level ? 160 : 159) });
		};
		Rooms(TEXT("U02"), TEXT("U02"));
		for (double H : { 0., 5., 7., 7.8, 8.2, 9., 12., 14.19, 15.5, 16.2, 16.5, 17., 18., 21. }) for (int32 L = 0; L < 2; ++L) Cases.Add({ FString::Printf(TEXT("hour %.1f lamps %d"), H, L), TEXT("U02"), 52, 355, H, 0, L == 1, Living });
		for (int32 Day : { 67, 172, 265, 305 }) for (double H : { 1.5, 2.5, 6., 13., 19.5, 21.5 }) Cases.Add({ FString::Printf(TEXT("day %d hour %.1f"), Day, H), TEXT("U02"), 52, Day, H, 0, false, Living });
		for (int32 K = 1; K < 4; ++K) for (double H : { 9., 14.19, 16.5, 22. }) { Cases.Add({ FString::Printf(TEXT("weather %d hour %.1f"), K, H), TEXT("U02"), 52, 355, H, K, true, Living }); Cases.Add({ FString::Printf(TEXT("weather %d hour %.1f bed"), K, H), TEXT("U02"), 52, 355, H, K, false, FVector(330, -800, 3206) }); }
		for (int32 F = 51; F > 46; --F) Cases.Add({ FString::Printf(TEXT("floor %d"), F), TEXT("U02"), F, 355, 14.19, 0, false, Living });
		Rooms(TEXT("U03"), TEXT("U03")); Rooms(TEXT("L10"), TEXT("L10"));
		for (const FHome& H : Homes->All()) if (H.Key != TEXT("U02") && H.Key != TEXT("U03") && H.Key != TEXT("L10") && !FChar::IsDigit(H.Key[0])) Rooms(H.Key, *H.Key);
	}
	bool Tick(float)
	{
		UWorld* W = PlayWorld(); APlayerController* C = W ? W->GetFirstPlayerController() : nullptr; if (!C || !C->GetPawn() || !FindPanel(W)) return true;
		if (!Cases.Num()) Fill();
		if (Wait > 0) { --Wait; if (I < Cases.Num() && bApplied) Place(W, Cases[I].At, 180, -5); return true; }
		if (Step == 0) { C->ConsoleCommand(TEXT("DisableAllScreenMessages")); Click(W, TEXT("Winter")); Step = 1; Wait = 30; return true; }
		if (I >= Cases.Num())
		{
			FFileHelper::SaveStringToFile(Out, *File); UE_LOG(LogHighriseCheck, Log, TEXT("check done: %d places"), Cases.Num()); if (bQuit) FPlatformMisc::RequestExit(false); return false;
		}
		const FCase& Q = Cases[I]; AActor *Clock = FindActor(W, TEXT("BP_TimeOfDay_C")), *Sun = FindActor(W, TEXT("SunSky_C"));
		if (!bApplied)
		{
			if (Q.Unit != Now.Unit) { Click(W, Q.Unit); Now.Unit = Q.Unit; Wait = 8; return true; }
			const int32 F = Value(Clock, TEXT("Floor")); if (F != Q.Floor && Step < 40) { Click(W, F < Q.Floor ? TEXT("FloorUp") : TEXT("FloorDown")); ++Step; Wait = 4; return true; }
			if (Q.bLamps != Now.bLamps || I == 0) { Click(W, Q.bLamps ? TEXT("LOn") : TEXT("LOff")); Now.bLamps = Q.bLamps; }
			if (Q.Day != Now.Day || Q.Hour != Now.Hour) { Ask(Clock, FString::Printf(TEXT("SetDayOfYear %d"), Q.Day)); Ask(Clock, FString::Printf(TEXT("SetTimeOfDay %f"), Q.Hour)); Ask(Sun, TEXT("UpdateSun")); Now.Day = Q.Day; Now.Hour = Q.Hour; }
			if (Q.Sky != Now.Sky) { Weather(W, Q.Sky); Now.Sky = Q.Sky; }
			bApplied = true; Same = 0; Last.Reset(); Step = 1; Wait = 8; Place(W, Q.At, 180, -5); return true;
		}
		Place(W, Q.At, 180, -5); const FString R = Report(W); Same = R == Last ? Same + 1 : 0; Last = R; ++Step;
		if (Same >= 6 || Step > 120) { Out += Q.Name + R + (Same >= 6 ? TEXT(";still=1") : TEXT(";still=0")) + LINE_TERMINATOR; ++I; Step = 1; bApplied = false; }
		return true;
	}
};
static FAutoConsoleCommand CmdCheck(TEXT("Highrise.Check"), TEXT("file [quit]: writes down what the light does in every room, at many hours, in all weather"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A)
{
	TSharedRef<FCheckRun> R = MakeShared<FCheckRun>(); R->File = A.Num() ? A[0] : FString(TEXT("light.txt")); R->bQuit = A.Num() > 1;
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([R](float Dt) { return R->Tick(Dt); }));
}));
static FAutoConsoleCommand CmdSky(TEXT("Highrise.Sky"), TEXT("0 clear, 1 overcast, 2 rain, 3 low clouds"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A) { if (UWorld* W = PlayWorld()) Weather(W, A.Num() ? FCString::Atoi(*A[0]) : 0); }));
static FAutoConsoleCommand CmdClick(TEXT("Highrise.Click"), TEXT("presses buttons of the control panel, such as U02 Winter LOff FloorUp"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A) { if (UWorld* W = PlayWorld()) for (const FString& X : A) Click(W, X); }));
static FAutoConsoleCommand CmdSay(TEXT("Highrise.Say"), TEXT("file: writes down the light, every lamp, every picture volume and every object that shows"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A)
{
	UWorld* W = PlayWorld(); if (!W || !A.Num()) return; TArray<FString> L; L.Add(TEXT("light") + Report(W).Replace(TEXT(";"), TEXT("\nlight ")));
	if (UUserWidget* Q = FindPanel(W)) if (const FProperty* U = Q->GetClass()->FindPropertyByName(TEXT("CurUnit"))) { FString N; U->ExportText_InContainer(0, N, Q, nullptr, nullptr, PPF_None); L.Add(TEXT("unit ") + N); }
	const APlayerCameraManager* M = W->GetFirstPlayerController()->PlayerCameraManager; const FMinimalViewInfo V = M->GetCameraCacheView();
	L.Add(FString::Printf(TEXT("camera %s | %s | fov %.2f blend %.2f"), *V.Location.ToString(), *V.Rotation.ToString(), V.FOV, V.PostProcessBlendWeight));
	for (TActorIterator<APostProcessVolume> I(W); I; ++I) L.Add(FString::Printf(TEXT("volume %s on %d weight %.3f priority %.0f"), *I->GetName(), I->bEnabled, I->BlendWeight, I->Priority));
	for (TActorIterator<AActor> I(W); I; ++I) I->ForEachComponent(false, [&](UActorComponent* C)
	{
		if (const ULightComponent* X = Cast<ULightComponent>(C)) L.Add(FString::Printf(TEXT("lamp %s.%s shows %d strength %.3f color %s"), *I->GetName(), *C->GetName(), X->IsVisible() && !I->IsHidden(), X->Intensity, *X->LightColor.ToString()));
		else if (const UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) if (P->IsRegistered()) L.Add(FString::Printf(TEXT("object %s.%s shows %d hidden %d at %s"), *I->GetName(), *C->GetName(), P->IsVisible(), I->IsHidden() || P->bHiddenInGame, *P->GetComponentLocation().ToCompactString()));
	});
	L.Sort(); FFileHelper::SaveStringArrayToFile(L, *A[0]);
}));
static FAutoConsoleCommand CmdMap(TEXT("Highrise.Map"), TEXT("the map in the control panel: up, down, say, hover 5201, click 5201 (with a real mouse event)"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A)
{
	UWorld* W = PlayWorld(); UHighrisePanel* P = W ? W->GetSubsystem<UHighrisePanel>() : nullptr; if (!P || !A.Num()) return;
	if (A[0] == TEXT("up")) P->Step(1); else if (A[0] == TEXT("down")) P->Step(-1); else if (A[0] == TEXT("say")) { UE_LOG(LogHighriseCheck, Log, TEXT("panel: %s"), *P->Say()); }
	else if (A[0] == TEXT("show") && A.Num() > 1) P->Show(FCString::Atoi(*A[1]));
	else if (A[0] == TEXT("stand"))
	{
		const APawn* Q = W->GetFirstPlayerController()->GetPawn(); const FHome* H = W->GetSubsystem<UHighriseHomes>()->At(Q->GetActorLocation()); FString N; if (UUserWidget* X = FindPanel(W)) if (const FProperty* U = X->GetClass()->FindPropertyByName(TEXT("CurUnit"))) U->ExportText_InContainer(0, N, X, nullptr, nullptr, PPF_None);
		AActor* City = nullptr; for (TActorIterator<AActor> I(W); I && !City; ++I) if (I->ActorHasTag(TEXT("City"))) City = *I;
		UE_LOG(LogHighriseCheck, Log, TEXT("stands in %s, panel '%s', real number %s, city at %.0f, room floor at %.0f"), H ? *H->Key : TEXT("nothing"), *N, *UHighriseHomesLibrary::HomeNumber(W, N, W->GetSubsystem<UHighriseHomes>()->Floor()), City ? City->GetActorLocation().Z : 0., H ? H->Origin.Z : 0.);
	}
	else if (A.Num() > 1 && P->GetMap())
	{
		const FVector2D At = P->GetMap()->Spot(A[1]); FSlateApplication& S = FSlateApplication::Get(); if (At.X < 0) { UE_LOG(LogHighriseCheck, Log, TEXT("panel: %s is not on this map"), *A[1]); return; }
		const TSet<FKey> None, Left = { EKeys::LeftMouseButton }; auto Event = [&](const TSet<FKey>& Down, const FKey& K) { return FPointerEvent(0, 0, At, At - FVector2D(3, 3), Down, K, 0, FModifierKeysState()); };
		S.SetCursorPos(At); S.ProcessMouseMoveEvent(Event(None, EKeys::Invalid)); if (A[0] != TEXT("click")) return;
		TSharedPtr<FGenericWindow> Win; if (GEngine->GameViewport && GEngine->GameViewport->GetWindow()) Win = GEngine->GameViewport->GetWindow()->GetNativeWindow();
		const bool b1 = S.ProcessMouseButtonDownEvent(Win, Event(Left, EKeys::LeftMouseButton)), b2 = S.ProcessMouseButtonUpEvent(Event(None, EKeys::LeftMouseButton)); UE_LOG(LogHighriseCheck, Log, TEXT("panel: clicked %s at %s, taken %d %d"), *A[1], *At.ToString(), b1, b2);
	}
}));
static FAutoConsoleCommand CmdLook(TEXT("Highrise.Look"), TEXT("camera x y z, target x y z, angle of view"), FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& A)
{
	UWorld* W = PlayWorld(); if (!W || A.Num() < 7) return; double V[7]; for (int32 K = 0; K < 7; ++K) V[K] = FCString::Atod(*A[K]);
	const FVector At(V[0], V[1], V[2]); const FRotator R = (FVector(V[3], V[4], V[5]) - At).Rotation(); Place(W, At, R.Yaw, R.Pitch); W->GetFirstPlayerController()->ConsoleCommand(FString::Printf(TEXT("fov %f"), V[6]));
}));
#endif
