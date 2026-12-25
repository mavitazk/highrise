#include "HighriseHomes.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Components/SceneComponent.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogHighriseHomes, Log, All);

UHighriseHomes* UHighriseHomes::Get(const UObject* Context)
{
	UWorld* W = GEngine && Context ? GEngine->GetWorldFromContextObject(Context, EGetWorldErrorMode::ReturnNull) : nullptr;
	return W ? W->GetSubsystem<UHighriseHomes>() : nullptr;
}

void UHighriseHomes::Read()
{
	const UWorld* W = GetWorld(); const bool bPlay = W->IsGameWorld();
	if (bRead && bPlay) return;                                 // in the editor itself units can still be moved: look again
	Homes.Reset(); Levels.Reset(); TArray<FString> Names;
	FString S; TSharedPtr<FJsonObject> J; FString File = FPaths::ProjectContentDir() / TEXT("Data/homes.json");
#if !UE_BUILD_SHIPPING
	FParse::Value(FCommandLine::Get(), TEXT("-HomesList="), File);      // to try another list without touching the real one
#endif
	if (!FFileHelper::LoadFileToString(S, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J) || !J.IsValid())
	{
		if (!bRead) UE_LOG(LogHighriseHomes, Error, TEXT("cannot read %s"), *File);
		bRead = true; Levels.Add({ 31, 41, 41, 46 }); return;
	}
	for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("levels")))
	{
		const TSharedPtr<FJsonObject> L = V->AsObject(); const TArray<TSharedPtr<FJsonValue>>& F = L->GetArrayField(TEXT("floors"));
		Names.Add(L->GetStringField(TEXT("name"))); Levels.Add({ L->GetNumberField(TEXT("z")), (int32)L->GetIntegerField(TEXT("base")), (int32)F[0]->AsNumber(), (int32)F[1]->AsNumber(), L->GetBoolField(TEXT("hallway")) });
	}
	// The pieces of a unit are modelled from one starting point, so by far the most stand exactly there.
	TMap<FName, TMap<FIntVector, int32>> Spots;
	for (TActorIterator<AStaticMeshActor> I(W); I; ++I) for (const FName& T : I->Tags)
	{
		const FVector P = I->GetActorLocation() * 10; ++Spots.FindOrAdd(T).FindOrAdd(FIntVector(FMath::RoundToInt32(P.X), FMath::RoundToInt32(P.Y), FMath::RoundToInt32(P.Z)));
	}
	for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("units")))
	{
		const TSharedPtr<FJsonObject> U = V->AsObject(); const TArray<TSharedPtr<FJsonValue>>& B = U->GetArrayField(TEXT("border")); FHome H;
		H.Key = U->GetStringField(TEXT("key")); H.Button = H.Key; U->TryGetStringField(TEXT("button"), H.Button); H.Tag = FName(*U->GetStringField(TEXT("tag"))); for (const auto& N : U->GetArrayField(TEXT("names"))) H.Names.Add(N->AsString());
		H.X0 = B[0]->AsNumber(); H.X1 = B[1]->AsNumber(); H.Y0 = B[2]->AsNumber(); H.Y1 = B[3]->AsNumber();
		const TArray<TSharedPtr<FJsonValue>>* N4 = nullptr; if (U->TryGetArrayField(TEXT("except"), N4)) { H.N0 = (*N4)[0]->AsNumber(); H.N1 = (*N4)[1]->AsNumber(); H.M0 = (*N4)[2]->AsNumber(); H.M1 = (*N4)[3]->AsNumber(); }
		if (U->TryGetArrayField(TEXT("spot"), N4)) { H.bSpot = true; H.Spot = FVector((*N4)[0]->AsNumber(), (*N4)[1]->AsNumber(), (*N4)[2]->AsNumber()); }
		H.Built = Names.Find(U->GetStringField(TEXT("built")));
		H.Origin = FVector(0, 0, Levels[H.Built].Z); int32 Most = 4;      // versions from before a unit was finished have few pieces: it is where it was built
		if (const TMap<FIntVector, int32>* M = Spots.Find(H.Tag)) for (const auto& Q : *M) if (Q.Value > Most) { Most = Q.Value; H.Origin = FVector(Q.Key) / 10; }
		const TSharedPtr<FJsonObject>* Was = nullptr; const bool bOld = H.Shift(Levels).IsNearlyZero(1.) && U->TryGetObjectField(TEXT("was"), Was); const TSharedPtr<FJsonObject> F0 = bOld ? *Was : U;
		H.Belongs = Names.Find(F0->GetStringField(TEXT("level"))); for (const auto& N : F0->GetObjectField(TEXT("homes"))->Values) H.Numbers.Add(FCString::Atoi(*FString(*N.Key)), N.Value->AsString());
		for (int32 K = 0; K < Levels.Num(); ++K) if (FMath::Abs(Levels[K].Z - H.Origin.Z) < FMath::Abs(Levels[H.Level].Z - H.Origin.Z)) H.Level = K;
		H.Low = Levels[H.Level].Low; H.High = Levels[H.Level].High;      // an older version, where it still stands on another level: the floors of that level
		if (H.Level == H.Belongs) { TArray<int32> F; H.Numbers.GetKeys(F); H.Low = FMath::Min(F); H.High = FMath::Max(F); }
		Homes.Add(MoveTemp(H));
	}
	if (!bRead) for (const FHome& H : Homes) UE_LOG(LogHighriseHomes, Log, TEXT("homes: %s stands at %.1f %.1f %.1f, floors %d to %d"), *H.Key, H.Origin.X, H.Origin.Y, H.Origin.Z, H.Low, H.High);
	bRead = true;
}

FVector FHome::Shift(const TArray<FHomeLevel>& L) const { return Origin - FVector(0, 0, L[Built].Z); }
bool FHome::Has(const FVector& P) const
{
	const FVector Q = P - Origin; if (N0 < Q.X && Q.X < N1 && M0 < Q.Y && Q.Y < M1) return false;
	return X0 < Q.X && Q.X < X1 && Y0 < Q.Y && Q.Y < Y1 && -UHighriseHomes::Below < Q.Z && Q.Z < UHighriseHomes::Above;
}

const FHome* UHighriseHomes::At(const FVector& P)
{
	Read();
	const FHome* First = nullptr; int32 F = 0;
	for (const FHome& H : Homes) if (H.Has(P)) { if (!First) F = Floor(); if (H.On(F)) return &H; if (!First) First = &H; }
	return First;
}
FIntPoint UHighriseHomes::Floors(const FVector& P)
{
	Read(); FIntPoint R(MAX_int32, MIN_int32);
	for (const FHome& H : Homes) if (H.Has(P)) R = FIntPoint(FMath::Min(R.X, H.Low), FMath::Max(R.Y, H.High));
	if (R.X > R.Y) { const FHomeLevel& L = LevelAt(P.Z); R = FIntPoint(L.Low, L.High); }
	return R;
}
int32 UHighriseHomes::Floor()
{
	if (!Clock.IsValid()) for (TActorIterator<AActor> I(GetWorld()); I; ++I) if (I->GetClass()->GetName() == TEXT("BP_TimeOfDay_C")) { Clock = *I; break; }
	const FIntProperty* N = Clock.IsValid() ? FindFProperty<FIntProperty>(Clock->GetClass(), TEXT("Floor")) : nullptr; return N ? N->GetPropertyValue_InContainer(Clock.Get()) : 0;
}
const FHome* UHighriseHomes::Find(const FString& Key) { Read(); return Homes.FindByPredicate([&](const FHome& H) { return H.Key == Key; }); }
FVector UHighriseHomes::Shift(const FString& Key) { const FHome* H = Find(Key); return H ? H->Shift(Levels) : FVector::ZeroVector; }
const FHome* UHighriseHomes::Named(const FString& Name, int32 Floor)
{
	Read(); return Homes.FindByPredicate([&](const FHome& H) { return H.Low <= Floor && Floor <= H.High && H.Names.Contains(Name); });
}
const FHomeLevel& UHighriseHomes::LevelAt(double Z)
{
	Read(); int32 K = 0; while (K + 1 < Levels.Num() && Z > (Levels[K].Z + Levels[K + 1].Z) / 2) ++K;      // the space between two levels is empty
	return Levels[K];
}

static uint32 FloorBit(int32 F) { return F >= 32 && F < 64 ? 1u << (F - 32) : 0; }

void UHighriseHomes::ShowOnly(const FHome& H, int32 Floor)
{
	const bool bSame = Shown == H.Key; if (bSame && ShownFloor == Floor) return;
	const uint32 Bit = FloorBit(Floor); ShownFloor = Floor;
	for (auto& P : Pieces) if (Shown.IsEmpty() || P.Key == Shown || P.Key == H.Key) for (const FPiece& C : P.Value) if (C.Part.IsValid() && (!bSame || C.Floors)) C.Part->SetHiddenInGame(P.Key != H.Key || (C.Floors && !(C.Floors & Bit)));
	if (bSame) return;
	Shown = H.Key;
	// The floor of the building, up to its outside walls (glass at the edge of a home mirrors what stands beside it), and up to four boxes around the border of this home; a fifth fills the corner that belongs to the neighbour.
	constexpr double X0 = -30, X1 = 3870, Y0 = -3870, Y1 = 30, Gap = 8, Tall = 330, Thin = 20;
	const double A0 = H.X0 + H.Origin.X - Gap, A1 = H.X1 + H.Origin.X + Gap, B0 = H.Y0 + H.Origin.Y - Gap, B1 = H.Y1 + H.Origin.Y + Gap;
	const double M0 = FMath::Max(A0, X0), M1 = FMath::Min(A1, X1); const double OX = H.Origin.X, OY = H.Origin.Y;
	const double Box[5][4] = { { X0, A0, Y0, Y1 }, { A1, X1, Y0, Y1 }, { M0, M1, Y0, B0 }, { M0, M1, B1, Y1 },
		{ H.N0 + OX + (H.N0 > H.X0 ? Gap : -Gap), H.N1 + OX - (H.N1 < H.X1 ? Gap : -Gap), H.M0 + OY + (H.M0 > H.Y0 ? Gap : -Gap), FMath::Min(H.M1 + OY - (H.M1 < H.Y1 ? Gap : -Gap), Y1) } };
	for (int32 K = 0; K < Fill.Num(); ++K) if (AActor* A = Fill[K].Get())
	{
		const bool bUse = K < 5 && Box[K][1] - Box[K][0] > Thin && Box[K][3] - Box[K][2] > Thin; A->SetActorHiddenInGame(!bUse); A->SetActorEnableCollision(bUse);
		if (bUse) A->SetActorTransform(FTransform(FRotator::ZeroRotator, FVector((Box[K][0] + Box[K][1]) / 2, (Box[K][2] + Box[K][3]) / 2, H.Origin.Z + Tall / 2), FVector(Box[K][1] - Box[K][0], Box[K][3] - Box[K][2], Tall) / 100), false, nullptr, ETeleportType::TeleportPhysics);
	}
	UE_LOG(LogHighriseHomes, Log, TEXT("homes: showing only %s"), *H.Key);
}

static bool IsOpen(AActor* A) { const FBoolProperty* P = FindFProperty<FBoolProperty>(A->GetClass(), TEXT("IsOpen")); return P && P->GetPropertyValue_InContainer(A); }

void UHighriseHomes::MovePairs()
{
	for (FPair& P : Pairs)
	{
		AActor* D[2] = { P.Door[0].Get(), P.Door[1].Get() }; if (!D[0] || !D[1]) continue;
		bool Now[2] = { IsOpen(D[0]), IsOpen(D[1]) };
		if (Now[0] != Now[1])                                   // the one that was just tapped leads
		{
			const int32 Lead = Now[0] != P.bWas[0] ? 0 : 1, Other = 1 - Lead;
			if (const FBoolProperty* Q = FindFProperty<FBoolProperty>(D[Other]->GetClass(), TEXT("IsOpen"))) { Q->SetPropertyValue_InContainer(D[Other], Now[Lead]); Now[Other] = Now[Lead]; }
		}
		P.bWas[0] = Now[0]; P.bWas[1] = Now[1];
	}
}

void UHighriseHomes::Tick(float Dt)
{
	const UWorld* W = GetWorld(); if (!W->IsGameWorld()) return;
	Read();
	if (!bEntries)
	{
		bEntries = true;
		// The blueprint that lets the lamps of one home burn at a time has its own list of homes, by tag: add the ones it does not know.
		for (TActorIterator<AActor> I(W); I; ++I) if (I->GetClass()->GetName() == TEXT("BP_LightCuller_C")) if (const FArrayProperty* Z = FindFProperty<FArrayProperty>(I->GetClass(), TEXT("Zones"))) if (const FNameProperty* N = CastField<FNameProperty>(Z->Inner))
		{
			FScriptArrayHelper A(Z, Z->ContainerPtrToValuePtr<void>(*I)); TSet<FName> Known; for (int32 K = 0; K < A.Num(); ++K) Known.Add(N->GetPropertyValue(A.GetRawPtr(K)));
			for (const FHome& H : Homes) if (!Known.Contains(H.Tag)) { N->SetPropertyValue(A.GetRawPtr(A.AddValue()), H.Tag); UE_LOG(LogHighriseHomes, Log, TEXT("homes: lamps of %s can burn"), *H.Key); }
		}
		for (TActorIterator<AActor> I(W); I; ++I) for (const FName& T : I->Tags) { const FString S = T.ToString(); if (S.StartsWith(TEXT("Entry_"))) { FEntry E; E.Door = *I; E.Key = S.Mid(6); Entries.Add(E); } if (S == TEXT("Fill")) Fill.Add(*I); }
		TMap<FName, TArray<AActor*>> Twins; for (TActorIterator<AActor> I(W); I; ++I) for (const FName& T : I->Tags) if (T.ToString().StartsWith(TEXT("Pair_"))) Twins.FindOrAdd(T).Add(*I);
		for (auto& T : Twins) if (T.Value.Num() == 2) { FPair P; for (int32 K = 0; K < 2; ++K) { P.Door[K] = T.Value[K]; P.bWas[K] = IsOpen(T.Value[K]); } Pairs.Add(P); }
		if (Pairs.Num()) UE_LOG(LogHighriseHomes, Log, TEXT("homes: %d double doors move as one"), Pairs.Num());
		if (Fill.Num()) for (TActorIterator<AActor> I(W); I; ++I) for (const FName& T : I->Tags)
		{
			const FString S = T.ToString(); if (!S.StartsWith(TEXT("Home_"))) continue;
			uint32 On = 0; for (const FName& T2 : I->Tags) { TArray<FString> N; if (T2.ToString().StartsWith(TEXT("Floors_"))) { T2.ToString().Mid(7).ParseIntoArray(N, TEXT("_")); for (const FString& X : N) On |= FloorBit(FCString::Atoi(*X)); } }
			TInlineComponentArray<USceneComponent*> C(*I); for (USceneComponent* Q : C) if (!Q->bHiddenInGame) Pieces.FindOrAdd(S.Mid(5)).Add({ Q, On });
		}
	}
	MovePairs();
	if (!Entries.Num() && !Fill.Num()) return;
	const int32 F = Floor(); const APawn* P = UGameplayStatics::GetPlayerPawn(W, 0); const FHome* In = P ? At(P->GetActorLocation()) : nullptr;
	if (Fill.Num() && In) ShowOnly(*In, F);                        // between homes the last one stays
	for (FEntry& E : Entries)
	{
		const FHome* H = Find(E.Key); FBoolProperty* Open = E.Door.IsValid() ? FindFProperty<FBoolProperty>(E.Door->GetClass(), TEXT("IsOpen")) : nullptr; if (!H || !Open) continue;
		const bool bShut = Fill.Num() || !Levels[H->Level].bHallway || (!H->On(F) && In != H);      // without a hallway always; otherwise never lock someone in
		if (bShut != E.bShut) { if (bShut) E.bWasOpen = Open->GetPropertyValue_InContainer(E.Door.Get()); else Open->SetPropertyValue_InContainer(E.Door.Get(), E.bWasOpen); E.bShut = bShut; }
		if (bShut) Open->SetPropertyValue_InContainer(E.Door.Get(), false);
		// Without a hallway a front door never opens. The door reads the E key in its own tick, so once it stands still that tick goes off and a tap does nothing.
		if (Fill.Num() && E.Still < 3)
		{
			const FDoubleProperty* Now = FindFProperty<FDoubleProperty>(E.Door->GetClass(), TEXT("Alpha"));
			E.Still = Now && FMath::Abs(Now->GetPropertyValue_InContainer(E.Door.Get())) < 1e-6 ? E.Still + 1 : 0;
			if (E.Still == 3) { E.Door->SetActorTickEnabled(false); UE_LOG(LogHighriseHomes, Log, TEXT("homes: front door of %s is shut for good"), *E.Key); }
		}
	}
}

static bool Player(const UObject* Context, UHighriseHomes*& S, FVector& P)
{
	S = UHighriseHomes::Get(Context); const APawn* W = S ? UGameplayStatics::GetPlayerPawn(Context, 0) : nullptr; P = W ? W->GetActorLocation() : FVector::ZeroVector; return S != nullptr;
}
int32 UHighriseHomesLibrary::LowestFloor(const UObject* Context) { UHighriseHomes* S; FVector P; return Player(Context, S, P) ? S->Floors(P).X : 41; }
int32 UHighriseHomesLibrary::HighestFloor(const UObject* Context) { UHighriseHomes* S; FVector P; return Player(Context, S, P) ? S->Floors(P).Y : 46; }
int32 UHighriseHomesLibrary::CityBase(const UObject* Context) { UHighriseHomes* S; FVector P; return Player(Context, S, P) ? S->LevelAt(P.Z).Base : 41; }
FString UHighriseHomesLibrary::UnitAt(const UObject* Context, FVector Point) { UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->At(Point) : nullptr; return H ? H->Key : FString(); }
FVector UHighriseHomesLibrary::UnitOrigin(const UObject* Context, const FString& Key) { UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->Find(Key) : nullptr; return H ? H->Origin : FVector::ZeroVector; }
FString UHighriseHomesLibrary::UnitNamed(const UObject* Context, const FString& Name, int32 Floor) { UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->Named(Name, Floor) : nullptr; return H ? H->Key : FString(); }
FVector UHighriseHomesLibrary::UnitShift(const UObject* Context, const FString& Key) { UHighriseHomes* S = UHighriseHomes::Get(Context); return S ? S->Shift(Key) : FVector::ZeroVector; }
int32 UHighriseHomesLibrary::StartFloor(const UObject* Context, const FString& Key) { UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->Find(Key) : nullptr; return H ? FMath::Clamp(S->LevelAt(H->Origin.Z).Base, H->Low, H->High) : 41; }
int32 UHighriseHomesLibrary::TopFloor(const UObject* Context, const FString& Key) { UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->Find(Key) : nullptr; return H ? H->High : 0; }
FString UHighriseHomesLibrary::HomeNumber(const UObject* Context, const FString& Name, int32 Floor)
{
	UHighriseHomes* S = UHighriseHomes::Get(Context); const FHome* H = S ? S->Named(Name, Floor) : nullptr; if (!H) return FString();
	if (const FString* N = H->Numbers.Find(Floor)) return *N;
	return FString::Printf(TEXT("%d%s"), Floor, *H->Numbers.CreateConstIterator().Value().Right(2));
}
