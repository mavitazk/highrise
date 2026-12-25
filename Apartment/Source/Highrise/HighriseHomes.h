#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Subsystems/WorldSubsystem.h"
#include "HighriseHomes.generated.h"

struct FHomeLevel { double Z = 0; int32 Base = 0, Low = 0, High = 0; bool bHallway = true; };
/** One unit from Content/Data/homes.json, and where it stands in this apartment. */
struct FHome
{
	FString Key, Button; TArray<FString> Names; FName Tag; int32 Built = 0, Belongs = 0; double X0 = 0, X1 = 0, Y0 = 0, Y1 = 0;
	double N0 = 0, N1 = 0, M0 = 0, M1 = 0;                      // a corner inside that border which belongs to the neighbour: x from, to, y from, to
	TMap<int32, FString> Numbers;                               // floor and real number, as in the list
	FVector Origin = FVector::ZeroVector; int32 Level = 0;      // where the starting point of its model stands
	int32 Low = 0, High = 0;                                    // its lowest and highest floor there
	FVector Spot = FVector::ZeroVector; bool bSpot = false;     // where you arrive: x, y from the starting point of its model, and the way you look. For homes without a button of their own in the control panel
	FVector Shift(const TArray<FHomeLevel>& L) const;           // how far it has moved from where its model was made
	bool Has(const FVector& P) const;                           // this point is inside its border
	bool On(int32 Floor) const { return Level == Belongs ? Numbers.Contains(Floor) : Low <= Floor && Floor <= High; }
};

/**
 * The one place that knows which unit is where, on which floors, and under which number. Light, floor buttons, city height and photo names all ask here, in the editor's Play and in the app.
 * Floors and numbers come from Content/Data/homes.json (made by Source/Units/homes/make_list.py). Where a unit stands is read from the apartment itself, so a unit that is moved takes its light and floors along, and older versions keep working.
 */
UCLASS()
class UHighriseHomes : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UHighriseHomes, STATGROUP_Tickables); }
	static UHighriseHomes* Get(const UObject* Context);
	/** The unit around this point, or nothing. Two layouts can share a spot, each on its own floors: the one that exists on the current floor counts. When none does, the first one, so a unit you walk into from another floor keeps its light. */
	const FHome* At(const FVector& P);
	/** Lowest and highest floor of all units in this spot together, or of the hallway. */
	FIntPoint Floors(const FVector& P);
	/** The floor the player is on, from BP_TimeOfDay. */
	int32 Floor();
	const FHome* Find(const FString& Key);
	FVector Shift(const FString& Key);
	/** The unit the control panel calls this, on this floor. Two units are called 06. */
	const FHome* Named(const FString& Name, int32 Floor);
	const TArray<FHome>& All() { Read(); return Homes; }
	const FHomeLevel& LevelAt(double Z);
	/** How far above its floor a unit still counts, in cm, and how far below. */
	static constexpr double Above = 309, Below = 6;
private:
	void Read();
	TArray<FHome> Homes; TArray<FHomeLevel> Levels; bool bRead = false;
	TWeakObjectPtr<AActor> Clock;
	/** One home at a time: with boxes tagged Fill in the apartment, only the home the player is in is shown and the boxes fill the rest of its floor, so no daylight comes in from behind. Every piece carries the tag Home_<unit>.
	 *  Versions without such boxes show everything, as before. Uses the hidden-in-game switch of each part, which the Hide button and the lamp culling do not touch. */
	void ShowOnly(const FHome& H, int32 Floor);
	/** A piece with a tag such as Floors_47_49 only shows on those floors: the windows of a home differ from floor to floor. */
	struct FPiece { TWeakObjectPtr<USceneComponent> Part; uint32 Floors = 0; };
	TMap<FString, TArray<FPiece>> Pieces; TArray<TWeakObjectPtr<AActor>> Fill; FString Shown; int32 ShownFloor = 0;
	/** Front doors, by their tag Entry_<unit>. They stay shut on floors where the home behind them does not exist, and always when one home is shown at a time. */
	struct FEntry { TWeakObjectPtr<AActor> Door; FString Key; bool bShut = false, bWasOpen = false; int32 Still = 0; };
	TArray<FEntry> Entries; bool bEntries = false;
	/** Double doors: two doors with the same tag Pair_<name> open and shut as one. */
	struct FPair { TWeakObjectPtr<AActor> Door[2]; bool bWas[2] = { false, false }; };
	TArray<FPair> Pairs;
	void MovePairs();
};

/** The same questions, for Blueprints and Python. */
UCLASS()
class UHighriseHomesLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Lowest floor the home or hallway around the player exists on. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static int32 LowestFloor(const UObject* Context);
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static int32 HighestFloor(const UObject* Context);
	/** The floor at which the city stands at its starting height, for the level the player is on. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static int32 CityBase(const UObject* Context);
	/** Key of the unit around a point, such as L10; empty outside. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static FString UnitAt(const UObject* Context, FVector Point);
	/** Where the starting point of a unit's model stands. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static FVector UnitOrigin(const UObject* Context, const FString& Key);
	/** Key of the unit with this name in the control panel on this floor; empty when there is none. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static FString UnitNamed(const UObject* Context, const FString& Name, int32 Floor);
	/** How far a unit has moved from where its model was made. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static FVector UnitShift(const UObject* Context, const FString& Key);
	/** The floor a unit's button goes to: the one where the city stands at its starting height, or the nearest one the unit exists on. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static int32 StartFloor(const UObject* Context, const FString& Key);
	/** Highest floor of a unit. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static int32 TopFloor(const UObject* Context, const FString& Key);
	/** Real number of the home, such as U02; empty when there is none. */
	UFUNCTION(BlueprintPure, Category = "Highrise", meta = (WorldContext = "Context")) static FString HomeNumber(const UObject* Context, const FString& Name, int32 Floor);
};
