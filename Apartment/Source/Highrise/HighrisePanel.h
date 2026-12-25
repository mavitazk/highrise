#pragma once
#include "CoreMinimal.h"
#include "Components/Button.h"
#include "Components/Widget.h"
#include "Subsystems/WorldSubsystem.h"
#include "HighrisePanel.generated.h"

class SHighriseMap; class UTextBlock; class UUserWidget; class UWidgetTree; class UPanelWidget; class UPanelSlot; struct FHome;

/** One home on the map of a floor. Lit when its model exists in this apartment. */
struct FMapHome { FString Number, Key; double Beds = 0; TArray<FVector2f> Outline; FVector2f Label = FVector2f::ZeroVector; TArray<FBox2f> Parts; };

/** A button with a plain function behind it, for the parts of the panel that are added while playing. */
UCLASS()
class UHighriseButton : public UButton
{
	GENERATED_BODY()
public:
	UHighriseButton(const FObjectInitializer& O);
	TFunction<void()> Do;
	UFUNCTION() void Press() { if (Do) Do(); }
};

/** The map of one floor: click a lit home to go there. */
UCLASS()
class UHighriseMap : public UWidget
{
	GENERATED_BODY()
public:
	TArray<FMapHome> Homes; FString Me; FSlateFontInfo Font; float Side = 212;
	TFunction<void(const FMapHome&)> Pick;
	const FMapHome* Hover() const;
	void Changed();                                             // after Homes or Me
	FVector2D Spot(const FString& Number) const;                // where a home is on the screen, for tests
	virtual void ReleaseSlateResources(bool bChildren) override;
protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	TSharedPtr<SHighriseMap> Map;
};

/**
 * What is added to the control panel while playing, in the editor and in the app: the floor map in place of the unit buttons, the real number of the home as the title, the Weather row and O key (when the compiled light runs) and High, Auto, Low.
 * The panel asset is not changed, so older versions keep their buttons: the map comes only in apartments that show one home at a time (boxes tagged Fill). Design: Docs/Sheets/Units/floor-map-panel.html.
 */
UCLASS()
class UHighrisePanel : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UHighrisePanel, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type T) const override { return T == EWorldType::Game || T == EWorldType::PIE; }
	virtual void Deinitialize() override;
	/** One floor up or down: along with the home when it has the same layout there, otherwise only the map. */
	void Step(int32 By);
	void Show(int32 Floor);                                     // only the map
	void Go(const FMapHome& H);
	void Quality(int32 I);                                      // 0 High, 1 Auto, 2 Low
	UHighriseMap* GetMap() const { return Map; }
	FString Say() const;
private:
	bool Start();
	void AddMap(); void AddQuality(); void AddWeather();
	void Info(); void Marks();
	const FHome* Mine() const;
	int32 Floor() const; void SetFloor(int32 F);
	UWidget* Find(const TCHAR* Name) const;
	UTextBlock* Words(const TCHAR* Like, const FString& S);
	UHighriseButton* Button(const TCHAR* Like, const FString& S, TFunction<void()> Do);
	UPanelSlot* Add(UPanelWidget* Box, UWidget* W, const UWidget* Like);      // with the same spacing as another part
	void Look(UButton* B, bool bOn, bool bTile = false);
	UPROPERTY() TObjectPtr<UUserWidget> Panel;
	UPROPERTY() TObjectPtr<AActor> Clock;
	UPROPERTY() TObjectPtr<UHighriseMap> Map;
	UPROPERTY() TObjectPtr<UTextBlock> Title;
	UPROPERTY() TObjectPtr<UTextBlock> Sub;
	UPROPERTY() TObjectPtr<UTextBlock> Number;
	UPROPERTY() TObjectPtr<UTextBlock> Note;
	UPROPERTY() TObjectPtr<UHighriseButton> Up;
	UPROPERTY() TObjectPtr<UHighriseButton> Down;
	UPROPERTY() TArray<TObjectPtr<UButton>> Grades;
	UPROPERTY() TArray<TObjectPtr<UButton>> Skies;
	struct FPlan { FString Number; int32 Low = 0, High = 0; FMapHome Home; }; TArray<FPlan> Plans; TArray<int32> Floors;
	int32 Shown = 0, Last = 0, Grade = 1, Sky = -1; FString LastKey, LastNote; bool bReady = false, bWeather = false;
};
