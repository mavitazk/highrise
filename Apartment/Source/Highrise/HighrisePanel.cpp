#include "HighrisePanel.h"
#include "HighriseHomes.h"
#include "HighriseLight.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateColorBrush.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
#include "Components/ButtonSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Widgets/SLeafWidget.h"

DEFINE_LOG_CATEGORY_STATIC(LogHighrisePanel, Log, All);

static FLinearColor Hex(const TCHAR* H) { return FLinearColor::FromSRGBColor(FColor::FromHex(H)); }
static FString Beds(double N) { return FString::Printf(TEXT("%d bedroom"), (int32)N); }

// ---------------------------------------------------------------- the map

class SHighriseMap : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SHighriseMap) {} SLATE_END_ARGS()
	void Construct(const FArguments&, UHighriseMap* InOwner) { Owner = InOwner; SetCanTick(false); }
	virtual bool SupportsKeyboardFocus() const override { return false; }      // the keys stay with the player
	virtual FVector2D ComputeDesiredSize(float) const override { const float S = Owner.IsValid() ? Owner->Side : 212; return FVector2D(S, S); }

	int32 At(const FGeometry& G, const FVector2D& Screen) const
	{
		if (!Owner.IsValid()) return -1; const FVector2f P = FVector2f(G.AbsoluteToLocal(Screen)) * (1000 / Owner->Side);
		return Owner->Homes.IndexOfByPredicate([&](const FMapHome& H) { return H.Parts.ContainsByPredicate([&](const FBox2f& B) { return B.IsInside(P); }); });
	}
	void Point(int32 I) { if (I != Hover) { Hover = I; Invalidate(EInvalidateWidgetReason::Paint); } }
	virtual FReply OnMouseMove(const FGeometry& G, const FPointerEvent& E) override { Point(At(G, E.GetScreenSpacePosition())); return FReply::Unhandled(); }
	virtual void OnMouseLeave(const FPointerEvent& E) override { SLeafWidget::OnMouseLeave(E); Point(-1); Held.Empty(); }
	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& E) override
	{
		const int32 I = At(G, E.GetScreenSpacePosition()); Held = I >= 0 && E.GetEffectingButton() == EKeys::LeftMouseButton ? Owner->Homes[I].Number : FString(); return FReply::Handled();      // also between homes: a click on the map never reaches the room behind it
	}
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& E) override { return OnMouseButtonDown(G, E); }
	virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& E) override
	{
		const int32 I = At(G, E.GetScreenSpacePosition()); if (I >= 0 && Owner->Homes[I].Number == Held && Owner->Pick) { const FMapHome H = Owner->Homes[I]; Held.Empty(); Owner->Pick(H); } return FReply::Handled();
	}
	virtual FCursorReply OnCursorQuery(const FGeometry& G, const FPointerEvent& E) const override
	{
		const int32 I = At(G, E.GetScreenSpacePosition()); return FCursorReply::Cursor(I >= 0 && !Owner->Homes[I].Key.IsEmpty() && Owner->Homes[I].Number != Owner->Me ? EMouseCursor::Hand : EMouseCursor::Default);
	}
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override
	{
		if (!Owner.IsValid()) return Layer;
		static const FSlateColorBrush White(FLinearColor::White); static const FLinearColor Lit = Hex(TEXT("4A5163")), Over = Hex(TEXT("626B82")), Mine = Hex(TEXT("F2B45C")), Off = Hex(TEXT("24262B")), Gap = Hex(TEXT("17181B")), Rim = Hex(TEXT("3A3D45")), Dark = Hex(TEXT("1B1C1F")), Dim = Hex(TEXT("8D929D"));
		const float K = Owner->Side / 1000; const float Alpha = Style.GetColorAndOpacityTint().A; auto Tint = [&](FLinearColor C) { C.A *= Alpha; return C; };
		const TSharedRef<FSlateFontMeasure> Ruler = FSlateApplication::Get().GetRenderer()->GetFontMeasureService(); const float Px = G.Scale;
		for (int32 Pass = 0; Pass < 2; ++Pass) for (int32 I = 0; I < Owner->Homes.Num(); ++I)      // first all homes, then their edges and numbers
		{
			const FMapHome& H = Owner->Homes[I]; const bool bMe = H.Number == Owner->Me, bLit = !H.Key.IsEmpty();
			if (!Pass)
			{
				const FLinearColor C = bMe ? Mine : bLit ? (I == Hover ? Over : Lit) : Off;
				for (const FBox2f& B : H.Parts) FSlateDrawElement::MakeBox(Out, Layer + 1, G.ToPaintGeometry(B.GetSize() * K, FSlateLayoutTransform(B.Min * K)), &White, ESlateDrawEffect::None, Tint(C));
				continue;
			}
			TArray<FVector2f> L; for (const FVector2f& P : H.Outline) L.Add(P * K); L.Add(FVector2f(H.Outline[0]) * K); L.Add(FVector2f(H.Outline[1]) * K);
			FSlateDrawElement::MakeLines(Out, Layer + (bLit ? 3 : 2), G.ToPaintGeometry(), MoveTemp(L), ESlateDrawEffect::None, Tint(bLit ? Gap : Rim), true, bLit ? 2.f : 1.f);
			FSlateFontInfo F = Owner->Font; const FString T = H.Number.Right(2); const FVector2f Z = FVector2f(Ruler->Measure(T, F, Px)) / Px;
			FSlateDrawElement::MakeText(Out, Layer + 4, G.ToPaintGeometry(Z, FSlateLayoutTransform(H.Label * K - Z / 2)), T, F, ESlateDrawEffect::None, Tint(bMe ? Dark : bLit ? FLinearColor::White : Dim));
		}
		return Layer + 4;
	}
	TWeakObjectPtr<UHighriseMap> Owner; int32 Hover = -1; FString Held;
};

TSharedRef<SWidget> UHighriseMap::RebuildWidget() { return SAssignNew(Map, SHighriseMap, this); }
void UHighriseMap::ReleaseSlateResources(bool bChildren) { Super::ReleaseSlateResources(bChildren); Map.Reset(); }
const FMapHome* UHighriseMap::Hover() const { return Map && Homes.IsValidIndex(Map->Hover) ? &Homes[Map->Hover] : nullptr; }
void UHighriseMap::Changed() { if (Map) { if (!Homes.IsValidIndex(Map->Hover)) Map->Hover = -1; Map->Invalidate(EInvalidateWidgetReason::Paint); } }
FVector2D UHighriseMap::Spot(const FString& N) const { const FMapHome* H = Homes.FindByPredicate([&](const FMapHome& Q) { return Q.Number == N; }); return H && Map ? FVector2D(Map->GetTickSpaceGeometry().LocalToAbsolute(H->Label * (Side / 1000))) : FVector2D(-1, -1); }

UHighriseButton::UHighriseButton(const FObjectInitializer& O) : Super(O) { InitIsFocusable(false); if (!IsTemplate()) OnClicked.AddDynamic(this, &UHighriseButton::Press); }

/** A shape with straight corners as boxes next to each other: hit test and fill. Edges that are off by a hair count as straight. */
static TArray<FBox2f> Boxes(const TArray<FVector2f>& O)
{
	TArray<float> X, Y; for (const FVector2f& P : O) { X.AddUnique(P.X); Y.AddUnique(P.Y); } X.Sort(); Y.Sort(); TArray<FBox2f> R;
	auto In = [&](const FVector2f& P) { bool b = false; for (int32 I = 0, J = O.Num() - 1; I < O.Num(); J = I++) if ((O[I].Y > P.Y) != (O[J].Y > P.Y) && P.X < (O[J].X - O[I].X) * (P.Y - O[I].Y) / (O[J].Y - O[I].Y) + O[I].X) b = !b; return b; };
	for (int32 K = 0; K + 1 < Y.Num(); ++K) for (int32 I = 0; I + 1 < X.Num(); ++I)
	{
		if (!In(FVector2f((X[I] + X[I + 1]) / 2, (Y[K] + Y[K + 1]) / 2))) continue;
		if (R.Num() && R.Last().Min.Y == Y[K] && R.Last().Max.X == X[I]) R.Last().Max.X = X[I + 1]; else R.Add(FBox2f(FVector2f(X[I], Y[K]), FVector2f(X[I + 1], Y[K + 1])));
	}
	return R;
}

// ---------------------------------------------------------------- quality

struct FSetting { const TCHAR* Name; float High, Low; };
static const FSetting Settings[] = { { TEXT("r.RayTracing.Shadows"), 1, 0 }, { TEXT("r.Lumen.HardwareRayTracing"), 1, 0 }, { TEXT("sg.GlobalIlluminationQuality"), 3, 2 }, { TEXT("sg.ReflectionQuality"), 3, 2 }, { TEXT("r.MegaLights.EnableForProject"), 1, 0 },
	{ TEXT("r.ScreenPercentage"), 80, 67 } };                   // High is 80% sharp (the owner, 2026-12-24)
static TArray<float> AtStart;                                   // Auto: as Unreal starts, with the sharpness it picks for the screen. Read once, before anything changes it

void UHighrisePanel::Quality(int32 I)
{
	Grade = I;
	for (int32 K = 0; K < UE_ARRAY_COUNT(Settings); ++K) if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Settings[K].Name))
	{
		const float Want = I == 0 ? Settings[K].High : I == 2 ? Settings[K].Low : AtStart[K]; if (V->GetFloat() != Want) V->Set(*FString::SanitizeFloat(Want, 0), ECVF_SetByConsole);
	}
	Marks(); UE_LOG(LogHighrisePanel, Log, TEXT("panel: quality %s"), I == 0 ? TEXT("High") : I == 1 ? TEXT("Auto") : TEXT("Low"));
}

// ---------------------------------------------------------------- building blocks

UWidget* UHighrisePanel::Find(const TCHAR* Name) const { UWidget* W = Panel->WidgetTree->FindWidget(FName(Name)); if (!W) UE_LOG(LogHighrisePanel, Warning, TEXT("panel: no part %s"), Name); return W; }
UTextBlock* UHighrisePanel::Words(const TCHAR* Like, const FString& S)
{
	UTextBlock* T = Panel->WidgetTree->ConstructWidget<UTextBlock>(); const UTextBlock* L = Cast<UTextBlock>(Find(Like)); T->SetText(FText::FromString(S)); if (!L) return T;
	T->SetFont(L->GetFont()); T->SetColorAndOpacity(L->GetColorAndOpacity()); T->SetShadowOffset(L->GetShadowOffset()); T->SetShadowColorAndOpacity(L->GetShadowColorAndOpacity()); return T;
}
UHighriseButton* UHighrisePanel::Button(const TCHAR* Like, const FString& S, TFunction<void()> Do)
{
	UHighriseButton* B = Panel->WidgetTree->ConstructWidget<UHighriseButton>(); const UButton* L = Cast<UButton>(Find(Like)); B->Do = MoveTemp(Do);
	if (L) { B->SetStyle(L->GetStyle()); B->SetBackgroundColor(L->GetBackgroundColor()); B->SetColorAndOpacity(L->GetColorAndOpacity()); }
	UTextBlock* T = Words(*FString::Printf(TEXT("%s_T"), Like), S); B->SetContent(T);
	if (UButtonSlot* Q = Cast<UButtonSlot>(T->Slot)) { Q->SetPadding(FMargin(0)); Q->SetHorizontalAlignment(HAlign_Center); Q->SetVerticalAlignment(VAlign_Center); }
	return B;
}
UPanelSlot* UHighrisePanel::Add(UPanelWidget* Box, UWidget* W, const UWidget* Like)
{
	struct FKeep { FMargin P; FSlateChildSize Z; EHorizontalAlignment H; EVerticalAlignment V; } K{ FMargin(0), FSlateChildSize(ESlateSizeRule::Automatic), HAlign_Fill, VAlign_Fill };
	if (const UVerticalBoxSlot* A = Like ? Cast<UVerticalBoxSlot>(Like->Slot) : nullptr) K = { A->GetPadding(), A->GetSize(), A->GetHorizontalAlignment(), A->GetVerticalAlignment() };
	else if (const UHorizontalBoxSlot* B = Like ? Cast<UHorizontalBoxSlot>(Like->Slot) : nullptr) K = { B->GetPadding(), B->GetSize(), B->GetHorizontalAlignment(), B->GetVerticalAlignment() };
	UPanelSlot* S = Box->AddChild(W);                           // a part that is already in the box moves to the end
	if (UVerticalBoxSlot* A = Cast<UVerticalBoxSlot>(S)) { A->SetPadding(K.P); A->SetSize(K.Z); A->SetHorizontalAlignment(K.H); A->SetVerticalAlignment(K.V); }
	else if (UHorizontalBoxSlot* B = Cast<UHorizontalBoxSlot>(S)) { B->SetPadding(K.P); B->SetSize(K.Z); B->SetHorizontalAlignment(K.H); B->SetVerticalAlignment(K.V); }
	return S;
}
void UHighrisePanel::Look(UButton* B, bool bOn, bool)
{
	static const FLinearColor Amber(.8879f, .4564f, .1022f), Ink(.007f, .008f, .0103f);
	B->SetBackgroundColor(bOn ? Amber : FLinearColor::Transparent); B->SetColorAndOpacity(bOn ? Ink : FLinearColor::White);
	const UTextBlock* L = Cast<UTextBlock>(Panel->WidgetTree->FindWidget(FName(TEXT("B_LOn_T")))); if (UTextBlock* T = Cast<UTextBlock>(B->GetContent())) if (L) { FSlateFontInfo F = L->GetFont(); F.TypefaceFontName = bOn ? FName(TEXT("SemiBold")) : FName(TEXT("Medium")); T->SetFont(F); }
}

// ---------------------------------------------------------------- start

bool UHighrisePanel::Start()
{
	UWorld* W = GetWorld(); if (!UGameplayStatics::GetPlayerPawn(W, 0)) return false;
	TArray<UUserWidget*> Found; UWidgetBlueprintLibrary::GetAllWidgetsOfClass(W, Found, UUserWidget::StaticClass(), false);
	for (UUserWidget* X : Found) if (X->GetClass()->GetName() == TEXT("WBP_ControlPanel_C")) Panel = X;
	if (!Panel || !Panel->WidgetTree) return false;
	bool bOne = false; for (TActorIterator<AActor> I(W); I; ++I) { if (I->GetClass()->GetName() == TEXT("BP_TimeOfDay_C")) Clock = *I; if (I->ActorHasTag(TEXT("Fill"))) bOne = true; }
	if (!AtStart.Num()) for (const FSetting& S : Settings) { const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(S.Name); AtStart.Add(V ? V->GetFloat() : 0); }
	AddQuality(); Quality(1);
	if (bOne && Clock) AddMap();
	return true;
}
void UHighrisePanel::AddQuality()
{
	UPanelWidget* Row = Cast<UPanelWidget>(Find(TEXT("H_Qual"))); UButton* High = Cast<UButton>(Find(TEXT("B_QHigh"))); UButton* Low = Cast<UButton>(Find(TEXT("B_QLow"))); USizeBox* HighBox = Cast<USizeBox>(Find(TEXT("SZ_QHigh"))); UWidget* LowBox = Find(TEXT("SZ_QLow"));
	if (!Row || !High || !Low || !HighBox || !LowBox) return;
	// The two old buttons switch to 100% and 67% by themselves, so new ones take their place.
	const TCHAR* Names[] = { TEXT("High"), TEXT("Auto"), TEXT("Low") }; HighBox->SetVisibility(ESlateVisibility::Collapsed); LowBox->SetVisibility(ESlateVisibility::Collapsed);
	for (int32 I = 0; I < 3; ++I)
	{
		USizeBox* Z = Panel->WidgetTree->ConstructWidget<USizeBox>(); Z->SetHeightOverride(HighBox->GetHeightOverride()); Add(Row, Z, I < 2 ? HighBox : LowBox);
		UHighriseButton* B = Button(TEXT("B_LOff"), Names[I], [this, I] { Quality(I); }); Z->SetContent(B); Grades.Add(B);
	}
}
void UHighrisePanel::AddMap()
{
	FString S; TSharedPtr<FJsonObject> J; const TArray<TSharedPtr<FJsonValue>>* M = nullptr;
	if (!FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/homes.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J) || !J.IsValid() || !J->TryGetArrayField(TEXT("map"), M)) { UE_LOG(LogHighrisePanel, Error, TEXT("panel: no map in homes.json")); return; }
	for (const TSharedPtr<FJsonValue>& V : *M)
	{
		const TSharedPtr<FJsonObject> O = V->AsObject(); FPlan P; P.Number = O->GetStringField(TEXT("number")); P.Home.Beds = O->GetNumberField(TEXT("bedrooms"));
		P.Low = O->GetArrayField(TEXT("floors"))[0]->AsNumber(); P.High = O->GetArrayField(TEXT("floors"))[1]->AsNumber(); for (int32 F = P.Low; F <= P.High; ++F) Floors.AddUnique(F);
		auto Two = [](const TArray<TSharedPtr<FJsonValue>>& A) { return FVector2f(A[0]->AsNumber(), A[1]->AsNumber()); };
		P.Home.Label = Two(O->GetArrayField(TEXT("label"))); for (const TSharedPtr<FJsonValue>& Q : O->GetArrayField(TEXT("outline"))) P.Home.Outline.Add(Two(Q->AsArray())); P.Home.Parts = Boxes(P.Home.Outline); Plans.Add(MoveTemp(P));
	}
	Floors.Sort();
	UPanelWidget* Box = Cast<UPanelWidget>(Find(TEXT("VB"))); UPanelWidget* Head = Cast<UPanelWidget>(Find(TEXT("Header"))); USizeBox* Tile = Cast<USizeBox>(Find(TEXT("SZ_FloorUp"))); UWidget* Div = Find(TEXT("Div3")); if (!Box || !Head || !Tile || !Div) return;
	UWidgetTree* T = Panel->WidgetTree; const TArray<UWidget*> Old = Box->GetAllChildren(); const int32 Cut = Old.IndexOfByKey(Div);
	for (int32 I = 0; I < Cut; ++I) Old[I]->SetVisibility(ESlateVisibility::Collapsed);      // unit buttons and the old floor row

	UHorizontalBox* Row = T->ConstructWidget<UHorizontalBox>(); if (UVerticalBoxSlot* Q = Cast<UVerticalBoxSlot>(Add(Box, Row, nullptr))) Q->SetPadding(FMargin(0, 0, 0, 12));
	auto Square = [&](const TCHAR* Like, const TCHAR* Sign, int32 By) { USizeBox* Z = T->ConstructWidget<USizeBox>(); Z->SetWidthOverride(Tile->GetWidthOverride()); Z->SetHeightOverride(Tile->GetHeightOverride()); UHighriseButton* B = Button(Like, Sign, [this, By] { Step(By); }); Z->SetContent(B); Add(Row, Z, Tile); return B; };
	Down = Square(TEXT("B_FloorDown"), TEXT("\u2212"), -1);
	UVerticalBox* Mid = T->ConstructWidget<UVerticalBox>(); if (UHorizontalBoxSlot* Q = Cast<UHorizontalBoxSlot>(Row->AddChild(Mid))) { Q->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); Q->SetVerticalAlignment(VAlign_Center); }
	Number = Words(TEXT("FloorNum"), TEXT("")); for (UTextBlock* X : { Words(TEXT("L_Floor"), TEXT("FLOOR")), Number.Get() }) if (UVerticalBoxSlot* Q = Cast<UVerticalBoxSlot>(Mid->AddChild(X))) Q->SetHorizontalAlignment(HAlign_Center);
	Up = Square(TEXT("B_FloorUp"), TEXT("+"), 1);

	Map = T->ConstructWidget<UHighriseMap>(); if (const USizeBox* W = Cast<USizeBox>(Find(TEXT("SB_L")))) Map->Side = W->GetWidthOverride();
	if (const UTextBlock* L = Cast<UTextBlock>(Find(TEXT("B_LOn_T")))) { Map->Font = L->GetFont(); Map->Font.Size = 11; Map->Font.TypefaceFontName = TEXT("Medium"); }
	Map->Pick = [this](const FMapHome& H) { Go(H); };
	if (UVerticalBoxSlot* Q = Cast<UVerticalBoxSlot>(Box->AddChild(Map))) { Q->SetPadding(FMargin(0, 0, 0, 6)); Q->SetHorizontalAlignment(HAlign_Left); }
	UHighriseButton* Back = Button(TEXT("B_LOff"), TEXT(""), [this] { Show(Floor()); }); Note = Cast<UTextBlock>(Back->GetContent());
	if (const UTextBlock* L = Cast<UTextBlock>(Find(TEXT("FloorRange")))) { FSlateFontInfo F = L->GetFont(); F.Size = 10; Note->SetFont(F); } if (UButtonSlot* Q = Cast<UButtonSlot>(Note->Slot)) Q->SetHorizontalAlignment(HAlign_Left);
	USizeBox* Line = T->ConstructWidget<USizeBox>(); Line->SetHeightOverride(18); Line->SetContent(Back); if (UVerticalBoxSlot* Q = Cast<UVerticalBoxSlot>(Box->AddChild(Line))) Q->SetPadding(FMargin(0, 0, 0, 10));
	for (int32 I = Cut; I < Old.Num(); ++I) Add(Box, Old[I], Old[I]);                       // the rest of the panel below it

	Title = Words(TEXT("HeaderUnit"), TEXT("")); Sub = Words(TEXT("HeaderSub"), TEXT("")); Add(Head, Title, Find(TEXT("HeaderUnit"))); Add(Head, Sub, Find(TEXT("HeaderSub")));
	for (const TCHAR* N : { TEXT("HeaderUnit"), TEXT("HeaderSub") }) if (UWidget* X = Find(N)) X->SetVisibility(ESlateVisibility::Collapsed);
	UE_LOG(LogHighrisePanel, Log, TEXT("panel: map with %d layouts on %d floors"), Plans.Num(), Floors.Num());
}
void UHighrisePanel::AddWeather()
{
	const UHighriseLight* L = GetWorld()->GetSubsystem<UHighriseLight>(); const TArray<FString> Names = L->Skies(); bWeather = true;
	UPanelWidget* Box = Cast<UPanelWidget>(Find(TEXT("VB"))); UPanelWidget* Hints = Cast<UPanelWidget>(Find(TEXT("HintRow"))); const UBorder* Like = Cast<UBorder>(Find(TEXT("Track_L"))); USizeBox* Tile = Cast<USizeBox>(Find(TEXT("SZ_LAuto"))); if (!Box || !Hints || !Like || !Tile) return;
	UWidgetTree* T = Panel->WidgetTree; Add(Box, Words(TEXT("L_Lights"), TEXT("WEATHER")), Find(TEXT("L_Lights")));
	UBorder* Track = T->ConstructWidget<UBorder>(); Track->SetBrush(Like->Background); Track->SetBrushColor(Like->GetBrushColor()); Track->SetPadding(Like->GetPadding()); Add(Box, Track, Like);
	UVerticalBox* Rows = T->ConstructWidget<UVerticalBox>(); Track->SetContent(Rows); UHorizontalBox* Row = nullptr;
	for (int32 I = 0; I < Names.Num(); ++I)                     // two by two: four names do not fit side by side
	{
		if (I % 2 == 0) { Row = T->ConstructWidget<UHorizontalBox>(); if (UVerticalBoxSlot* Q = Cast<UVerticalBoxSlot>(Rows->AddChild(Row))) Q->SetPadding(FMargin(0, I ? 4 : 0, 0, 0)); }
		USizeBox* Z = T->ConstructWidget<USizeBox>(); Z->SetHeightOverride(Tile->GetHeightOverride()); Add(Row, Z, Find(I % 2 ? TEXT("SZ_LOff") : TEXT("SZ_LAuto")));
		UHighriseButton* B = Button(TEXT("B_LOff"), Names[I], [this, I] { if (UHighriseLight* Q = GetWorld()->GetSubsystem<UHighriseLight>()) Q->SetSky(I); }); Z->SetContent(B); Skies.Add(B);
	}
	for (const TCHAR* N : { TEXT("L_Qual"), TEXT("Track_Q") }) if (UWidget* X = Find(N)) Add(Box, X, X);      // Quality stays the bottom row
	Add(Hints, Words(TEXT("HK3"), TEXT("O")), Find(TEXT("HK3"))); Add(Hints, Words(TEXT("HD3"), TEXT(" weather")), Find(TEXT("HD3")));
	for (const TCHAR* N : { TEXT("HK4"), TEXT("HD4"), TEXT("HK5"), TEXT("HD5"), TEXT("HK6"), TEXT("HD6") }) if (UWidget* X = Find(N)) Add(Hints, X, X);
}

// ---------------------------------------------------------------- playing

int32 UHighrisePanel::Floor() const { return GetWorld()->GetSubsystem<UHighriseHomes>()->Floor(); }
void UHighrisePanel::SetFloor(int32 F)
{
	for (const TCHAR* N : { TEXT("Floor"), TEXT("Cmd") }) if (const FIntProperty* P = FindFProperty<FIntProperty>(Clock->GetClass(), N)) P->SetPropertyValue_InContainer(Clock.Get(), N[0] == 'F' ? F : 99);      // 99: the city goes to the height of this floor
}
const FHome* UHighrisePanel::Mine() const { return GetWorld()->GetSubsystem<UHighriseHomes>()->Find(LastKey); }

void UHighrisePanel::Show(int32 F)
{
	Shown = F; Map->Homes.Reset(); const TArray<FHome>& All = GetWorld()->GetSubsystem<UHighriseHomes>()->All(); const FHome* Me = Mine(); const FString* MyNumber = Me ? Me->Numbers.Find(Floor()) : nullptr; Map->Me = MyNumber ? *MyNumber : FString();
	for (const FPlan& P : Plans) if (P.Low <= F && F <= P.High)
	{
		FMapHome H = P.Home; H.Number = FString::Printf(TEXT("%d%s"), F, *P.Number); for (const FHome& Q : All) if (const FString* N = Q.Numbers.Find(F)) if (*N == H.Number) H.Key = Q.Key;
		Map->Homes.Add(MoveTemp(H));
	}
	Map->Changed(); Number->SetText(FText::AsNumber(F)); Down->SetIsEnabled(F > Floors[0]); Up->SetIsEnabled(F < Floors.Last()); Info();
}
void UHighrisePanel::Step(int32 By)
{
	if (!Map) return; const int32 I = Floors.Find(Shown) + By; if (!Floors.IsValidIndex(I)) return; const int32 F = Floors[I]; const FHome* H = Mine();
	if (Shown == Floor() && H && H->Numbers.Contains(F)) { SetFloor(F); Last = F; } Show(F);
}
void UHighrisePanel::Go(const FMapHome& To)
{
	if (To.Key.IsEmpty() || To.Number == Map->Me) return; UHighriseHomes* S = GetWorld()->GetSubsystem<UHighriseHomes>(); const FHome* H = S->Find(To.Key); if (!H) return;
	UButton* B = Cast<UButton>(Find(*(TEXT("B_") + H->Button))); if (!B) return;
	B->OnClicked.Broadcast();                                   // the old button knows the spot just inside the front door
	APawn* P = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	if (H->bSpot && P)                                          // a newer home: the button of any other home puts you on a floor, the place comes from the list, also on another level
	{
		P->SetActorLocation(FVector(H->Origin.X + H->Spot.X, H->Origin.Y + H->Spot.Y, P->GetActorLocation().Z + H->Origin.Z - S->LevelAt(P->GetActorLocation().Z).Z), false, nullptr, ETeleportType::TeleportPhysics);
		if (AController* C = P->GetController()) C->SetControlRotation(FRotator(0, H->Spot.Z, 0));
		if (const FStrProperty* N = FindFProperty<FStrProperty>(Panel->GetClass(), TEXT("CurUnit"))) N->SetPropertyValue_InContainer(Panel, H->Names[0]);
	}
	SetFloor(FCString::Atoi(*To.Number.Left(2))); LastKey = To.Key; Last = Floor(); Show(Last); UE_LOG(LogHighrisePanel, Log, TEXT("panel: to %s"), *To.Number);
}
void UHighrisePanel::Info()
{
	if (!Map || !Note) return; FString S; FLinearColor C = Hex(TEXT("D5D7DB")); const bool bAway = Shown != Floor();
	if (const FMapHome* H = Map->Hover()) S = H->Number + TEXT(", ") + Beds(H->Beds) + (H->Number == Map->Me ? TEXT(", you are here") : H->Key.IsEmpty() ? TEXT(", not built yet") : TEXT(""));
	else if (bAway) { S = TEXT("Back to ") + (Map->Me.IsEmpty() ? FString::Printf(TEXT("floor %d"), Floor()) : Map->Me); C = Hex(TEXT("F2B45C")); }
	if (S == LastNote) return; LastNote = S; Note->SetText(FText::FromString(S)); Note->SetColorAndOpacity(FSlateColor(C)); Note->GetParent()->SetVisibility(bAway ? ESlateVisibility::Visible : ESlateVisibility::HitTestInvisible);
}
void UHighrisePanel::Marks()
{
	for (int32 I = 0; I < Grades.Num(); ++I) Look(Grades[I], I == Grade);
	for (int32 I = 0; I < Skies.Num(); ++I) Look(Skies[I], I == Sky);
}

void UHighrisePanel::Tick(float Dt)
{
	Super::Tick(Dt); UWorld* W = GetWorld(); if (!W || !W->IsGameWorld()) return;
	if (!bReady && !(bReady = Start())) return;
	if (UHighriseLight* L = W->GetSubsystem<UHighriseLight>(); L && L->Ready())      // in Play with the Python light, that script adds the row
	{
		if (!bWeather) AddWeather();
		if (const APlayerController* C = W->GetFirstPlayerController(); C && C->WasInputKeyJustPressed(EKeys::O)) L->SetSky(L->GetSky() + 1);
		if (Sky != L->GetSky()) { Sky = L->GetSky(); Marks(); }
	}
	if (!Map) return;
	const int32 F = Floor(); const APawn* P = UGameplayStatics::GetPlayerPawn(W, 0); const FHome* In = P ? W->GetSubsystem<UHighriseHomes>()->At(P->GetActorLocation()) : nullptr;
	if (F != Last || (In && In->Key != LastKey))                // also after another way of getting there
	{
		if (In) LastKey = In->Key; Last = F; Show(F);
	}
	const FString Name = Map->Me.IsEmpty() ? FString::Printf(TEXT("Floor %d"), F) : Map->Me; if (Title->GetText().ToString() != Name) Title->SetText(FText::FromString(Name));
	const FMapHome* H = nullptr; FMapHome Q; for (const FPlan& X : Plans) if (X.Low <= F && F <= X.High && FString::Printf(TEXT("%d%s"), F, *X.Number) == Map->Me) { Q = X.Home; H = &Q; }
	const FString Under = H ? Beds(H->Beds) + FString::Printf(TEXT(", Floor %d"), F) : FString(); if (Sub->GetText().ToString() != Under) Sub->SetText(FText::FromString(Under));
	Info();
}
void UHighrisePanel::Deinitialize()
{
	if (bReady && AtStart.Num()) for (int32 K = 0; K < UE_ARRAY_COUNT(Settings); ++K) if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Settings[K].Name)) if (V->GetFloat() != AtStart[K]) V->Set(*FString::SanitizeFloat(AtStart[K], 0), ECVF_SetByConsole);      // the editor gets its own settings back
	Super::Deinitialize();
}
FString UHighrisePanel::Say() const
{
	FString S = FString::Printf(TEXT("map %d, player floor %d, title '%s' '%s', note '%s', quality %d, sky %d, lit"), Shown, Floor(), Title ? *Title->GetText().ToString() : TEXT(""), Sub ? *Sub->GetText().ToString() : TEXT(""), *LastNote, Grade, Sky);
	if (Map) for (const FMapHome& H : Map->Homes) if (!H.Key.IsEmpty()) S += TEXT(" ") + H.Number; return S + (Map ? FString::Printf(TEXT(", of %d"), Map->Homes.Num()) : TEXT(""));
}
