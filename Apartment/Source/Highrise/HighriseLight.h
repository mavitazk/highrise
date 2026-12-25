#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "HighriseLight.generated.h"

class UDirectionalLightComponent;
class UVolumetricCloudComponent;
class USkyAtmosphereComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class ULightComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UMaterialParameterCollection;
class APostProcessVolume;
class UUserWidget;
struct FPostProcessSettings;

/** Names of the nine picture settings the light works with, in this order. */
enum ELook { MinEv, MaxEv, Bias, WhiteTemp, WhiteTint, Bloom, Vignette, LocalShadow, LocalHighlight, LookCount };

/** A copy of those nine settings, with their switches. */
struct FLook
{
	float V[LookCount] = {};
	bool On[LookCount] = {};
	void Read(const FPostProcessSettings& P);
	void Write(FPostProcessSettings& P) const;
};

/** Some of the nine: which ones, and what they should be. */
struct FAim
{
	bool Has[LookCount] = {};
	float V[LookCount] = {};
	void Set(ELook K, float X) { Has[K] = true; V[K] = X; }
};

struct FRoomLook { FString Name; double X0, X1, Y0, Y1; float Ev, White; bool bWeather; bool Has(const FVector& Q) const { return X0 <= Q.X && Q.X <= X1 && Y0 <= Q.Y && Q.Y <= Y1; } };
/** The light of one unit. Where it stands, its floors and its names are in HighriseHomes. bHaze: the outdoor haze stays in it; bTopOnly: the fixed look only on its highest floor, and on the other floors only in LowRooms. */
struct FUnitLook { FString Key; TArray<FRoomLook> Rooms; TSet<FString> LowRooms; bool bHaze = false, bTopOnly = false; TArray<TWeakObjectPtr<ULightComponent>> Cans; };
/** The unit and the room around a point, both can be missing, and that point from the starting point of the unit. */
struct FSpot { const FUnitLook* U = nullptr; const FRoomLook* R = nullptr; FVector Q = FVector::ZeroVector; };
struct FSoftRoom { FAim Aim; FVector Sky = FVector::OneVector; };
/** The light of a unit by day with its lamps off. White 0: each room keeps its own. Side: other values for the rooms on the shaded side of a corner home. Ev: rooms far from the glass get a longer exposure. LampsOn: the same while the lamps are on; without it nothing changes then. */
struct FClean { FVector Sky = FVector::OneVector; float White = 6500.f, Unlit = 9000.f; TMap<FString, float> Rooms; TSet<FString> NoHaze; TMap<FString, float> Ev; TSet<FString> SideRooms; TSharedPtr<FClean> Side, LampsOn; };
struct FWeather { FString Name; bool bGrey; float Murk, Wet; };

/** The numbers in Content/Data/light.json. */
struct FLightData
{
	bool Load();
	FAim Profile, Soft;
	float RainFog, FogStart, FogFall, OvercastEv, OvercastWhite, OvercastMie, OvercastBottom, OvercastHeight, LowRise, LowDrop;
	float DayView, NightGlow, LampGlow, DuskGlow, ViewShade, Unlit, SoftView, SoftSun0, SoftSun1, Steps0, Steps1;
	int32 Low = 3;
	FVector FogDay, FogNight, DuskSky, NightSky;
	TMap<FName, float> GreyScalars; TMap<FName, FLinearColor> GreyVectors;
	TArray<FWeather> Weathers; TMap<FString, float> Tint; TSet<FString> ClearBaths; TMap<FString, FSoftRoom> SoftRooms;
	TArray<FUnitLook> Units; TMap<FString, FClean> Clean; bool bClean = false;
};

/**
 * The light of the apartment, in the app and in Play: sun, brightness and colour of each room, dusk, night, grey weather and floor finishes.
 * The same steps as class Study in Content/Python/u02_daylight.py, with the same numbers from Content/Data/light.json.
 * It also does this in the editor's Play, for the apartment and versions from 117 on. Older versions keep the Python script; "Highrise.Light 0" before Play brings it back everywhere.
 */
UCLASS()
class UHighriseLight : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UHighriseLight, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type T) const override { return T == EWorldType::Game || T == EWorldType::PIE; }

	/** 0 clear, 1 overcast, 2 rain, 3 low clouds. Returns the name. */
	FString SetSky(int32 I);
	UUserWidget* GetPanel() const { return Panel; }
	bool Ready() const { return bReady; }
	int32 GetSky() const { return Sky; }
	TArray<FString> Skies() const { TArray<FString> N; for (const FWeather& X : D.Weathers) N.Add(X.Name); return N; }

private:
	bool Start();
	void Refresh();
	void Switch(int32 Month, int32 Day, double Hour, int32 Floor, const FString& Unit);
	void Follow(float Dt);
	void SoftLight(float Dt);
	void SoftUndo();
	void CleanSky(float Dt);
	void PutSky();
	const FClean* CleanAt(const FSpot& S);
	void ClearMist();
	void EaseMist(float Dt);
	void ShadeView();
	void Evening();
	void LowClouds(float Dt);
	void FogLook();
	void ApplySky();
	void Expose(FPostProcessSettings& P);
	void Finish(int32 Floor);
	void TurnSun();

	FVector Camera() const;
	FSpot Here() const;
	const FUnitLook* LookOf(const FString& Key) const;
	bool Lit(const FSpot& S) const;
	float Elevation() const;
	double Number(const UObject* O, const TCHAR* Name) const;
	void SetNumber(UObject* O, const TCHAR* Name, double V) const;
	FString Text(const UObject* O, const TCHAR* Name) const;
	void Call(UObject* O, const TCHAR* Name) const;
	float Param(const UMaterialParameterCollection* C, const TCHAR* Name) const;
	void SetParam(UMaterialParameterCollection* C, const TCHAR* Name, float V) const;

	FLightData D;
	bool bReady = false, bBroken = false;
	UPROPERTY() TObjectPtr<UUserWidget> Panel;
	UPROPERTY() TObjectPtr<AActor> Sun;
	UPROPERTY() TObjectPtr<AActor> Clock;
	UPROPERTY() TObjectPtr<APostProcessVolume> Volume;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> Light;
	UPROPERTY() TObjectPtr<UVolumetricCloudComponent> Cloud;
	UPROPERTY() TObjectPtr<USkyAtmosphereComponent> Air;
	UPROPERTY() TObjectPtr<USkyLightComponent> SkyLight;
	UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Mist;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Shades;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Grey;
	UPROPERTY() TObjectPtr<UMaterialInterface> ClearCloud;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Puff;
	UPROPERTY() TObjectPtr<AActor> Puffs;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Lights;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Ext;
	UPROPERTY() TObjectPtr<UMaterialParameterCollection> Theme;

	// weather
	bool bOvercast = false; int32 Sky = 0; float Murk = 1.f, Rise = 0.f;
	float ClearBottom = 0, ClearHeight = 0, ClearMie = 0; bool bClearShadow = false;
	// exposure
	bool bFixed = false; FLook Original; float Look[3] = {};
	// soft cloudy light
	float Soft = 0.f; bool bSoftPut = false, bSoftAim = false, bSoftColor = false; FLook SoftPut, SoftBase; FSoftRoom SoftAim; FVector SoftColor = FVector::OneVector;
	// blue skylight
	FVector CleanNow = FVector::OneVector, SkyBase = FVector::OneVector;
	// haze
	bool bMistOff = false, bFogOff = false, bVolumetric = false; float MistFull = 0, MistNow = 0, MistStart = 0, MistFall = 0; FLinearColor MistColor, MistSky;
	// sun, evening, view
	bool bBeam = false; FRotator Beam = FRotator::ZeroRotator; float Eve = 0.f, Glow = 0.f, CityFog = 0.f, Through = 1.f, Themed = 0.f;
	double LastState[4] = {-1, -1, -1, -1}; FString LastUnit;
};
