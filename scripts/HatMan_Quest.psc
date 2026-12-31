Scriptname HatMan_Quest extends Quest
{The Hat Man. One teaspoon cures a cough. Several do not cure it any harder.}

; ---------- him, and his things ----------
Actor Property PlayerRef Auto
Activator Property HatMan_Watch Auto
Activator Property HatMan_Tilt Auto
Activator Property HatMan_Reach Auto
Activator Property HatMan_Loom Auto
Activator Property HatMan_Tip Auto
Activator Property HatMan_ClinicDoor Auto
Light Property HatMan_ColdLight Auto
Potion Property HatMan_Syrup Auto
Holotape Property HatMan_TapeAppt Auto
Armor Property HatMan_HisHat Auto
Static Property XMarker Auto
LeveledItem[] Property LootLists Auto

; ---------- places ----------
WorldSpace Property Commonwealth Auto
Cell Property HatMan_WardCell Auto
Cell Property MuseumOfWitchcraft01 Auto
Cell Property DunwichBorers01 Auto
ObjectReference Property WakeMarker Auto
ObjectReference Property EntryMarker Auto
ObjectReference Property HostRef Auto
Form[] Property DunwichStations Auto
Keyword Property ActorTypeDeathclaw Auto
Form Property MuseumTenant Auto
FormList Property HatMan_Enemies Auto
{Keywords for everything he is willing to stand behind.}

; ---------- settings ----------
GlobalVariable Property HatMan_Threshold Auto
{Doses before he arrives. Default 5.}
GlobalVariable Property HatMan_HoursPerDose Auto
{Game hours for one dose to wear off. Default 6.}
GlobalVariable Property HatMan_HauntHours Auto
{Game hours he stays if you do not sleep. Default 12.}
GlobalVariable Property HatMan_AllyChance Auto
{Percent chance, every few seconds of a fight, that he repays you. Default 12.}
GlobalVariable Property HatMan_Doses Auto
GlobalVariable Property GameHour Auto
ActorValue Property Health Auto
ActorValue Property ActionPoints Auto

; ---------- picture and sound ----------
ImageSpaceModifier Property HatMan_ImodUneasy Auto
ImageSpaceModifier Property HatMan_ImodHaunt Auto
ImageSpaceModifier Property HatMan_ImodFlash Auto
ImageSpaceModifier Property FadeToBlackImod Auto
ImageSpaceModifier Property HoldAtBlackImod Auto
ImageSpaceModifier Property FadeFromBlackImod Auto
Sound Property HatMan_SndArrive Auto
Sound Property HatMan_SndCatch Auto
Sound Property HatMan_SndWhisper Auto
Sound Property HatMan_SndHaunt Auto
Sound Property HatMan_SndStep Auto
Sound Property HatMan_SndLeave Auto
Sound Property HatMan_SndHum Auto

; ---------- words ----------
Message[] Property MsgDose Auto
{Index = doses still to go before he arrives, 0 unused.}
Message[] Property MsgStalk Auto
Message[] Property MsgReply Auto
Message[] Property MsgHostReply Auto
Message[] Property MsgAlly Auto
Message[] Property MsgDunwich Auto
Message Property MsgWelcome Auto
Message Property MsgArrive Auto
Message Property MsgCaught Auto
Message Property MsgCaughtAgain Auto
Message Property MsgAdmitted Auto
Message Property MsgAppointment Auto
Message Property MsgNotNow Auto
Message Property MsgDoorHome Auto
Message Property MsgBedside Auto
Message Property MsgLeaves Auto
Message Property MsgSleptItOff Auto
Message Property MsgAnother Auto
Message Property MsgHost Auto
Message Property MsgFriend Auto
Message Property MsgDunwichChamber Auto
Message Property MsgDunwichFollow Auto
Message Property MsgMuseum Auto
Message Property MsgMuseumSeen Auto
Message Property MsgMuseumLeave Auto

; ---------- state ----------
bool bStarted = false
bool bHaunting = false
bool bBusy = false
bool bVisited = false
bool bFriend = false
bool bWantsIn = false
bool bWantsSpoon = false
bool bWantsDischarge = false
bool bMuseum = false
bool bMuseumDone = false
bool bMuseumSeen = false
bool bDunwichFollow = false
bool bChamberSeen = false
int iPending = 0
int iCaught = 0
int iExtras = 0
int iStalkLine = 0
int iTick = 0
int iUnseen = 0
int iAlly = 0
int iMuseumWait = 0
int iHauntInstance = 0
float fHauntEnds = 0.0
float fLastDecay = 0.0
float fCalm = 0.0
float fAllyRest = 0.0
bool[] bStation

ObjectReference rWatch
ObjectReference rTilt
ObjectReference rReach
ObjectReference rLoom
ObjectReference rTip
ObjectReference rLight
ObjectReference rHim
ObjectReference rReturn
ObjectReference rDoor
ObjectReference[] rExtra
InputEnableLayer kHold

; where the player has actually stood. He uses these spots, so he is always on solid ground.
float[] fTrailX
float[] fTrailY
float[] fTrailZ
int iTrail = 0
int iTrailLen = 0
Cell cTrail

; timer 1: the main tick. timer 2 (game time): doses wear off.

Event OnQuestInit()
	StartTimer(3.0, 1)
EndEvent

Function Begin()
{Waits for the open Commonwealth, so nothing interrupts the opening or the walk out of the vault.}
	If bStarted || PlayerRef.GetWorldSpace() != Commonwealth
		Return
	EndIf
	bStarted = true
	fTrailX = new float[16]
	fTrailY = new float[16]
	fTrailZ = new float[16]
	rExtra = new ObjectReference[4]
	bStation = new bool[4]
	fLastDecay = Utility.GetCurrentGameTime()
	StockTheShelves()
	RegisterForPlayerSleep()
	StartTimerGameTime(1.0, 2)
	Utility.Wait(4.0)
	PlayerRef.AddItem(HatMan_TapeAppt, 1, true)
	PlayerRef.AddItem(HatMan_Syrup, 6, true)
	MsgWelcome.Show()
	SetObjectiveDisplayed(10)
EndFunction

Function Maintenance()
{Runs on every load. Never leaves the player stuck, or the sound missing, or the timer dead.}
	If kHold != None && !bBusy
		ReleasePlayer()
	EndIf
	StartTimer(2.0, 1)
	If !bStarted
		Return
	EndIf
	RegisterForPlayerSleep()
	StartTimerGameTime(1.0, 2)
	If bHaunting
		HatMan_ImodHaunt.ApplyCrossFade(2.0)
		iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
	EndIf
EndFunction

Function StockTheShelves()
{Puts Hush-a-Bye wherever chems turn up. Added at runtime, so no list is overwritten and no patch is needed.}
	int i = 0
	While i < LootLists.Length
		If LootLists[i] != None
			int j = 0
			While j < 2
				LootLists[i].AddForm(HatMan_Syrup, 1, 1)
				j += 1
			EndWhile
		EndIf
		i += 1
	EndWhile
EndFunction

; =============================================================
;  Doses
; =============================================================
Function Drink()
{Called once per bottle. Menus pause timers, so ten bottles drunk in the Pip-Boy all land when it closes.}
	iPending += 1
	StartTimer(0.2, 1)
EndFunction

Event OnTimerGameTime(int aiTimerID)
	If aiTimerID == 2
		WearOff()
		StartTimerGameTime(1.0, 2)
	EndIf
EndEvent

Function WearOff()
	float fNow = Utility.GetCurrentGameTime()
	float fStep = HatMan_HoursPerDose.GetValue() / 24.0
	If fStep < 0.01
		fStep = 0.01
	EndIf
	While fNow - fLastDecay >= fStep && HatMan_Doses.GetValue() > 0.0
		HatMan_Doses.SetValue(HatMan_Doses.GetValue() - 1.0)
		fLastDecay += fStep
		If !bHaunting && HatMan_Doses.GetValue() < 1.0
			ImageSpaceModifier.RemoveCrossFade(4.0)
		EndIf
	EndWhile
	If HatMan_Doses.GetValue() <= 0.0
		fLastDecay = fNow
	EndIf
EndFunction

Function TakeDoses()
	WearOff()
	int iNew = iPending
	iPending = 0
	HatMan_Doses.SetValue(HatMan_Doses.GetValue() + iNew)
	fLastDecay = Utility.GetCurrentGameTime()
	If bHaunting
		fHauntEnds += (iNew * 2.0) / 24.0
		int i = 0
		While i < iNew && iExtras < 4
			AddAnother()
			i += 1
		EndWhile
		Return
	EndIf
	int iLeft = (HatMan_Threshold.GetValue() - HatMan_Doses.GetValue()) as int
	Cell cHere = PlayerRef.GetParentCell()
	If cHere == DunwichBorers01 || cHere == MuseumOfWitchcraft01 || cHere == HatMan_WardCell
		iLeft -= 2 ; he does not have far to come
	EndIf
	If iLeft <= 0
		Arrive()
	Else
		If iLeft > 4
			iLeft = 4
		EndIf
		MsgDose[iLeft].Show()
		If iLeft == 2
			HatMan_ImodUneasy.ApplyCrossFade(3.0)
			HatMan_SndWhisper.Play(PlayerRef)
		ElseIf iLeft == 1
			HatMan_ImodUneasy.ApplyCrossFade(1.0)
			MakeBodies()
			Glimpse(rWatch, 520.0, 24.0, 1.6)
		EndIf
	EndIf
EndFunction

; =============================================================
;  The loop
; =============================================================
Event OnTimer(int aiTimerID)
	If aiTimerID != 1
		Return
	EndIf
	If bBusy
		StartTimer(1.0, 1)
		Return
	EndIf
	bBusy = true
	Tick()
	bBusy = false
	If iPending > 0 || bWantsIn || bWantsSpoon || bWantsDischarge
		StartTimer(0.3, 1)
	ElseIf bHaunting
		StartTimer(0.8, 1)
	Else
		StartTimer(2.5, 1)
	EndIf
EndEvent

Function Tick()
	If !bStarted
		Begin()
		Return
	EndIf
	If PlayerRef.IsDead()
		EndHaunt()
		Return
	EndIf
	If bWantsDischarge
		bWantsDischarge = false
		GoHome()
	ElseIf bWantsSpoon
		bWantsSpoon = false
		Bedtime()
	ElseIf bWantsIn
		bWantsIn = false
		Admit(false)
	ElseIf iPending > 0
		TakeDoses()
	Else
		Places()
		If bHaunting
			Stalk()
		ElseIf bFriend
			RepayTheDebt()
		EndIf
		If bVisited && rDoor == None && !bHaunting
			PutTheDoorOut()
		EndIf
	EndIf
EndFunction

Function MakeBodies()
	If rWatch == None
		rWatch = PlayerRef.PlaceAtMe(HatMan_Watch, 1, true, true, false)
	EndIf
	If rTilt == None
		rTilt = PlayerRef.PlaceAtMe(HatMan_Tilt, 1, true, true, false)
	EndIf
	If rReach == None
		rReach = PlayerRef.PlaceAtMe(HatMan_Reach, 1, true, true, false)
	EndIf
	If rLoom == None
		rLoom = PlayerRef.PlaceAtMe(HatMan_Loom, 1, true, true, false)
	EndIf
	If rTip == None
		rTip = PlayerRef.PlaceAtMe(HatMan_Tip, 1, true, true, false)
	EndIf
	If rLight == None
		rLight = PlayerRef.PlaceAtMe(HatMan_ColdLight, 1, true, true, false)
	EndIf
EndFunction

bool Function Indoors()
	Cell cHere = PlayerRef.GetParentCell()
	Return cHere != None && cHere.IsInterior()
EndFunction

Function Face(ObjectReference akWho, ObjectReference akAt)
	akWho.SetAngle(0.0, 0.0, akWho.GetAngleZ() + akWho.GetHeadingAngle(akAt))
EndFunction

Function Stand(ObjectReference akWho, float fDX, float fDY, float fDZ)
{Puts a body at an offset from the player, looking at the player.}
	akWho.StopTranslation()
	akWho.MoveTo(PlayerRef, fDX, fDY, fDZ, false)
	Face(akWho, PlayerRef)
EndFunction

Function StandAhead(ObjectReference akWho, float fDistance, float fOffAngle = 0.0)
	float fA = PlayerRef.GetAngleZ() + fOffAngle
	Stand(akWho, fDistance * Math.sin(fA), fDistance * Math.cos(fA), 0.0)
EndFunction

Function Settle(ObjectReference akWho)
{Puts his feet on the nearest walkable ground: stairs indoors, slopes outdoors. If that is far away, he stays where he was.}
	float fDX = akWho.GetPositionX() - PlayerRef.GetPositionX()
	float fDY = akWho.GetPositionY() - PlayerRef.GetPositionY()
	float fDZ = akWho.GetPositionZ() - PlayerRef.GetPositionZ()
	akWho.MoveToNearestNavmeshLocation()
	If !Indoors()
		float fMX = akWho.GetPositionX() - PlayerRef.GetPositionX() - fDX
		float fMY = akWho.GetPositionY() - PlayerRef.GetPositionY() - fDY
		float fMZ = akWho.GetPositionZ() - PlayerRef.GetPositionZ() - fDZ
		If fMX * fMX + fMY * fMY + fMZ * fMZ > 40000.0
			akWho.MoveTo(PlayerRef, fDX, fDY, fDZ, false)
		EndIf
	EndIf
	Face(akWho, PlayerRef)
EndFunction

Function LightBehind(ObjectReference akWho)
{He is dark and so is the wasteland. A cold light at his back keeps the silhouette readable.}
	If rLight != None && akWho != None
		float fA = akWho.GetAngleZ()
		rLight.MoveTo(akWho, -85.0 * Math.sin(fA), -85.0 * Math.cos(fA), 150.0, false)
		If rLight.IsDisabled()
			rLight.EnableNoWait()
		EndIf
	EndIf
EndFunction

bool Function PlayerFacing(ObjectReference akWho)
	float fA = PlayerRef.GetHeadingAngle(akWho)
	Return fA < 58.0 && fA > -58.0
EndFunction

Function HoldPlayer()
	If kHold == None
		kHold = InputEnableLayer.Create()
		kHold.DisablePlayerControls(true, true, true, true, true, true, true, true, true, true, true)
	EndIf
	Game.ForceFirstPerson()
	PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ()) ; eyes level, in case the player was looking at the floor
EndFunction

Function ReleasePlayer()
	If kHold != None
		kHold.Delete()
		kHold = None
	EndIf
EndFunction

Function GoBlack()
	FadeToBlackImod.Apply()
	Utility.Wait(2.2)
	FadeToBlackImod.PopTo(HoldAtBlackImod)
EndFunction

Function ComeBack()
	HoldAtBlackImod.PopTo(FadeFromBlackImod)
EndFunction

Function Swap(ObjectReference akTo)
{He changes posture only while nobody is looking.}
	If rHim != akTo
		ObjectReference rOld = rHim
		rHim = akTo
		If rOld != None
			rOld.StopTranslation()
			rOld.DisableNoWait()
		EndIf
	EndIf
	If rHim.IsDisabled()
		rHim.EnableNoWait()
	EndIf
EndFunction

Function Glimpse(ObjectReference akBody, float fDistance, float fOffAngle, float fHow)
{Seen, then not.}
	StandAhead(akBody, fDistance, fOffAngle)
	Settle(akBody)
	akBody.EnableNoWait()
	HatMan_SndWhisper.Play(PlayerRef)
	Utility.Wait(fHow)
	HatMan_ImodFlash.Apply()
	akBody.DisableNoWait()
	HatMan_SndStep.Play(PlayerRef)
EndFunction

; =============================================================
;  He is here
; =============================================================
Function Arrive()
	StartHaunt()
	HoldPlayer()
	HatMan_SndWhisper.Play(PlayerRef)
	GoBlack()
	; the screen is black. If there is a wall in front of the player, turn the player until there is not.
	int iTry = 0
	bool bClear = false
	While iTry < 4 && !bClear
		StandAhead(rWatch, 165.0)
		Swap(rWatch)
		Utility.Wait(0.3)
		bClear = PlayerRef.HasDirectLOS(rWatch)
		If !bClear
			PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ() + 90.0) ; four misses is a full circle, back where we began
		EndIf
		iTry += 1
	EndWhile
	StandAhead(rWatch, 165.0)
	LightBehind(rWatch)
	HatMan_ImodHaunt.ApplyCrossFade(0.5)
	Utility.Wait(0.8)
	ComeBack()
	HatMan_SndArrive.Play(PlayerRef)
	Game.ShakeCamera(None, 0.6, 2.0)
	Game.ShakeController(0.8, 1.0, 2.0)
	HatMan_ImodFlash.Apply()
	Utility.Wait(4.5)
	int iAnswer = MsgArrive.Show()
	If iAnswer >= 0 && iAnswer < MsgReply.Length
		MsgReply[iAnswer].Show()
	EndIf
	If iAnswer == 3
		fHauntEnds -= (HatMan_HauntHours.GetValue() * 0.25) / 24.0 ; he appreciated that
	EndIf
	iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
	fCalm = 6.0
	HatMan_ImodFlash.Apply()
	If iAnswer == 0
		StandAhead(rReach, 330.0, 180.0) ; you looked away, so now he is behind you
		Swap(rReach)
		fCalm = 3.0
	Else
		StandAhead(rWatch, 470.0) ; further off, still looking. The rest is up to you.
		Settle(rWatch)
	EndIf
	LightBehind(rHim)
	ReleasePlayer()
EndFunction

Function StartHaunt()
	bHaunting = true
	iUnseen = 0
	iStalkLine = 0
	fHauntEnds = Utility.GetCurrentGameTime() + HatMan_HauntHours.GetValue() / 24.0
	MakeBodies()
EndFunction

Function AddAnother()
	If rExtra[iExtras] == None
		rExtra[iExtras] = PlayerRef.PlaceAtMe(HatMan_Tilt, 1, true, true, false)
	EndIf
	PlaceExtra(iExtras)
	rExtra[iExtras].EnableNoWait(true)
	iExtras += 1
	HatMan_SndStep.Play(PlayerRef)
	MsgAnother.Show(iExtras + 1)
EndFunction

Function PlaceExtra(int i)
	StandAhead(rExtra[i], Utility.RandomFloat(380.0, 640.0), 60.0 + i * 80.0 + Utility.RandomFloat(-20.0, 20.0))
	Settle(rExtra[i])
EndFunction

; =============================================================
;  Don't look away
; =============================================================
Function Stalk()
	iTick += 1
	If !bMuseum && Utility.GetCurrentGameTime() >= fHauntEnds
		Leave()
		Return
	EndIf
	DropBreadcrumb()
	If fCalm > 0.0
		fCalm -= 1.0
	EndIf
	If rHim == None
		Reappear()
		Return
	EndIf
	If rHim.GetParentCell() != PlayerRef.GetParentCell() && FarOrGone()
		Reappear()
		Return
	EndIf
	float fDist = PlayerRef.GetDistance(rHim)
	If fDist > 2600.0 && !bMuseum
		Reappear()
		Return
	EndIf
	float fDX = rHim.GetPositionX() - PlayerRef.GetPositionX()
	float fDY = rHim.GetPositionY() - PlayerRef.GetPositionY()
	float fDZ = rHim.GetPositionZ() - PlayerRef.GetPositionZ()
	bool bOtherFloor = Indoors() && (fDZ > 130.0 || fDZ < -130.0)
	If fDist < 118.0 && fCalm <= 0.0
		Catch()
		Return
	EndIf
	If bMuseum && !bMuseumSeen && fDist > 420.0 && !(PlayerFacing(rHim) && PlayerRef.HasDirectLOS(rHim))
		iUnseen = 0 ; he keeps his place on the upper floor until you find him
	ElseIf bOtherFloor
		; he does not come through ceilings. If you leave him upstairs too long, he takes the stairs you took.
		iUnseen += 1
		If iUnseen > 45 && iTrailLen > 3
			Reappear()
		EndIf
	ElseIf PlayerFacing(rHim) && (!Indoors() || PlayerRef.HasDirectLOS(rHim))
		iUnseen = 0
		If bMuseum && !bMuseumSeen
			bMuseumSeen = true
			HatMan_SndArrive.Play(PlayerRef)
			HatMan_ImodFlash.Apply()
			MsgMuseumSeen.Show()
		EndIf
		; watched, he does not step. He leans in, slower than you can be sure of.
		float fK = 100.0 / fDist
		If fK < 1.0
			rHim.TranslateTo(PlayerRef.GetPositionX() + fDX * fK, PlayerRef.GetPositionY() + fDY * fK, rHim.GetPositionZ(), 0.0, 0.0, rHim.GetAngleZ() + rHim.GetHeadingAngle(PlayerRef), 6.0, 50.0)
		EndIf
		PlayerRef.DamageValue(ActionPoints, 4.0)
	Else
		iUnseen += 1
		If fCalm <= 0.0 && iUnseen >= 2
			float fKeep = 0.66
			If fDist * fKeep < 112.0
				fKeep = 112.0 / fDist
			EndIf
			ObjectReference rNext = rWatch
			If fDist < 700.0
				rNext = rReach
			ElseIf iTick % 3 == 0
				rNext = rTilt
			EndIf
			Stand(rNext, fDX * fKeep, fDY * fKeep, fDZ * fKeep)
			Settle(rNext)
			Swap(rNext)
			LightBehind(rHim)
			HatMan_SndStep.Play(rHim)
			iUnseen = 0
		EndIf
	EndIf
	TendExtras()
	float fVol = 1.15 - fDist / 1400.0
	If fVol < 0.25
		fVol = 0.25
	ElseIf fVol > 1.0
		fVol = 1.0
	EndIf
	If iHauntInstance > 0
		Sound.SetInstanceVolume(iHauntInstance, fVol)
	EndIf
	If iTick % 45 == 0 && iStalkLine < MsgStalk.Length
		MsgStalk[iStalkLine].Show()
		If iStalkLine == 5
			HatMan_SndHum.Play(rHim)
		EndIf
		iStalkLine += 1
	EndIf
EndFunction

bool Function FarOrGone()
{A different cell outdoors is normal at a border. A different cell that is unloaded or indoors means the player used a door.}
	If !rHim.Is3DLoaded()
		Return true
	EndIf
	Return Indoors()
EndFunction

Function DropBreadcrumb()
	Cell cHere = PlayerRef.GetParentCell()
	If cHere != cTrail && (Indoors() || (cTrail != None && cTrail.IsInterior()))
		iTrailLen = 0
		iTrail = 0
	EndIf
	cTrail = cHere
	float fX = PlayerRef.GetPositionX()
	float fY = PlayerRef.GetPositionY()
	If iTrailLen > 0
		int iLast = (iTrail + 15) % 16
		float fMX = fX - fTrailX[iLast]
		float fMY = fY - fTrailY[iLast]
		If fMX * fMX + fMY * fMY < 14400.0
			Return
		EndIf
	EndIf
	fTrailX[iTrail] = fX
	fTrailY[iTrail] = fY
	fTrailZ[iTrail] = PlayerRef.GetPositionZ()
	iTrail = (iTrail + 1) % 16
	If iTrailLen < 16
		iTrailLen += 1
	EndIf
EndFunction

Function Reappear()
{Behind the player, on a spot the player has walked over if there is one far enough back.}
	MakeBodies()
	float fPX = PlayerRef.GetPositionX()
	float fPY = PlayerRef.GetPositionY()
	float fPZ = PlayerRef.GetPositionZ()
	float fSin = Math.sin(PlayerRef.GetAngleZ())
	float fCos = Math.cos(PlayerRef.GetAngleZ())
	int i = 0
	bool bPlaced = false
	While i < iTrailLen && !bPlaced
		int n = (iTrail + 15 - i + 16) % 16
		float fDX = fTrailX[n] - fPX
		float fDY = fTrailY[n] - fPY
		float fD2 = fDX * fDX + fDY * fDY
		If fD2 > 90000.0 && fD2 < 1440000.0 && (fDX * fSin + fDY * fCos) < 0.0
			Stand(rWatch, fDX, fDY, fTrailZ[n] - fPZ)
			bPlaced = true
		EndIf
		i += 1
	EndWhile
	If !bPlaced
		StandAhead(rWatch, 380.0, 180.0)
		Settle(rWatch)
	EndIf
	Swap(rWatch)
	LightBehind(rHim)
	iUnseen = 0
	If fCalm < 4.0
		fCalm = 4.0
	EndIf
EndFunction

Function TendExtras()
{One per tick keeps the cost flat however many there are.}
	If iExtras <= 0
		Return
	EndIf
	int i = iTick % iExtras
	ObjectReference r = rExtra[i]
	If !r.Is3DLoaded() || PlayerRef.GetDistance(r) > 1600.0
		PlaceExtra(i)
	ElseIf !PlayerFacing(r)
		Face(r, PlayerRef)
	EndIf
EndFunction

; =============================================================
;  He takes the last step
; =============================================================
Function Catch()
	iCaught += 1
	HoldPlayer()
	StandAhead(rLoom, 98.0)
	Swap(rLoom)
	LightBehind(rHim)
	HatMan_SndCatch.Play(PlayerRef)
	Game.ShakeCamera(None, 1.0, 2.4)
	Game.ShakeController(1.0, 1.0, 2.4)
	HatMan_ImodFlash.Apply()
	Utility.Wait(1.7)
	If !bVisited && !bMuseum && !bDunwichFollow && PlayerRef.GetParentCell() != HatMan_WardCell
		Admit(true) ; the first time, he takes you back to your bed
		Return
	EndIf
	GoBlack()
	; he takes strength and time. He never kills.
	PlayerRef.DamageValue(ActionPoints, PlayerRef.GetValue(ActionPoints))
	PlayerRef.DamageValue(Health, PlayerRef.GetValue(Health) * 0.4)
	GameHour.SetValue(GameHour.GetValue() + 3.0)
	If iCaught <= 2
		MsgCaught.Show()
	Else
		MsgCaughtAgain.Show(iCaught)
	EndIf
	fCalm = 14.0
	StandAhead(rWatch, 380.0, 12.0)
	Settle(rWatch)
	Swap(rWatch)
	LightBehind(rHim)
	Utility.Wait(0.8)
	ComeBack()
	ReleasePlayer()
EndFunction

; =============================================================
;  Sublevel B
; =============================================================
Function HeardReminder()
	SetObjectiveCompleted(10)
	If !bVisited
		SetObjectiveDisplayed(20)
	EndIf
EndFunction

Function KeepAppointment()
{From the holotape. The timer waits until the Pip-Boy is closed.}
	HeardReminder()
	bWantsIn = true
	StartTimer(0.3, 1)
EndFunction

Function EnterClinic()
	bWantsIn = true
	StartTimer(0.1, 1)
EndFunction

Function Admit(bool bTaken)
	If PlayerRef.GetParentCell() == HatMan_WardCell
		Return
	EndIf
	If PlayerRef.IsInCombat() && !bTaken
		MsgNotNow.Show()
		Return
	EndIf
	HoldPlayer()
	If !bTaken
		HatMan_SndHum.Play(PlayerRef)
	EndIf
	GoBlack()
	EndHaunt()
	If rReturn == None
		rReturn = PlayerRef.PlaceAtMe(XMarker, 1, true, false, false)
	Else
		rReturn.MoveTo(PlayerRef)
	EndIf
	If bTaken
		PlayerRef.MoveTo(WakeMarker)
		PlayerRef.RestoreValue(Health, 9999.0)
	Else
		PlayerRef.MoveTo(EntryMarker)
	EndIf
	Utility.Wait(1.0)
	If bTaken
		MsgAdmitted.Show()
	ElseIf !bVisited
		MsgAppointment.Show()
	EndIf
	SetObjectiveCompleted(10)
	SetObjectiveDisplayed(20)
	SetObjectiveCompleted(20)
	If !bFriend
		If !IsObjectiveCompleted(30)
			SetObjectiveDisplayed(30)
		EndIf
		SetObjectiveDisplayed(40)
	EndIf
	bVisited = true
	ComeBack()
	ReleasePlayer()
EndFunction

Function FoundNineteen()
	SetObjectiveDisplayed(30)
	SetObjectiveCompleted(30)
EndFunction

Function Discharge()
	bWantsDischarge = true
	StartTimer(0.1, 1)
EndFunction

Function GoHome()
{Back to wherever the player was standing before.}
	If rReturn == None
		Return
	EndIf
	HoldPlayer()
	GoBlack()
	EndHaunt()
	PlayerRef.MoveTo(rReturn)
	Utility.Wait(0.8)
	ComeBack()
	ReleasePlayer()
EndFunction

Function PutTheDoorOut()
{One freestanding clinic door in Sanctuary. Waits until the player is close, because the ground has to be loaded to stand it on.}
	ObjectReference rMark = Game.GetForm(0x00072A48) as ObjectReference
	If rMark == None || Indoors()
		Return
	EndIf
	If rMark.GetWorldSpace() != PlayerRef.GetWorldSpace() || PlayerRef.GetDistance(rMark) > 2500.0
		Return
	EndIf
	rDoor = rMark.PlaceAtMe(HatMan_ClinicDoor, 1, true, true, false)
	rDoor.MoveTo(rMark, 260.0, 260.0, 0.0, false)
	rDoor.MoveToNearestNavmeshLocation()
	rDoor.EnableNoWait()
	MsgDoorHome.Show()
EndFunction

Function LastSpoonful()
	bWantsSpoon = true
	StartTimer(0.1, 1)
EndFunction

Function Bedtime()
	If PlayerRef.IsInCombat()
		MsgNotNow.Show()
		Return
	EndIf
	If bFriend
		HatMan_SndHum.Play(HostRef)
		Return
	EndIf
	EndHaunt()
	MakeBodies()
	HoldPlayer()
	HatMan_SndWhisper.Play(PlayerRef)
	GoBlack()
	HostRef.EnableNoWait()
	PlayerRef.SetAngle(0.0, 0.0, PlayerRef.GetAngleZ() + PlayerRef.GetHeadingAngle(HostRef))
	HatMan_ImodHaunt.ApplyCrossFade(0.5)
	Utility.Wait(1.2)
	ComeBack()
	HatMan_SndArrive.Play(PlayerRef)
	Utility.Wait(3.5)
	int iAnswer = MsgHost.Show()
	HatMan_SndHum.Play(HostRef)
	If iAnswer >= 0 && iAnswer < MsgHostReply.Length
		MsgHostReply[iAnswer].Show()
	EndIf
	HatMan_ImodFlash.Apply()
	rTip.MoveTo(HostRef, 0.0, 0.0, 0.0, false)
	Face(rTip, PlayerRef)
	rTip.EnableNoWait()
	HostRef.DisableNoWait()
	Utility.Wait(3.0)
	PlayerRef.AddItem(HatMan_HisHat, 1)
	bFriend = true
	MsgFriend.Show()
	SetObjectiveCompleted(40)
	HatMan_ImodFlash.Apply()
	HatMan_SndLeave.Play(PlayerRef)
	rTip.DisableNoWait()
	ImageSpaceModifier.RemoveCrossFade(4.0)
	PlayerRef.RestoreValue(Health, 9999.0)
	ReleasePlayer()
EndFunction

; =============================================================
;  He owes you a good night
; =============================================================
Actor Function Nearest(ObjectReference[] kAll)
{The closest living enemy the player can see.}
	Actor kPick = None
	float fBest = 99999.0
	int i = 0
	While i < kAll.Length && i < 40
		Actor kWho = kAll[i] as Actor
		If WillHe(kWho)
			float fD = PlayerRef.GetDistance(kWho)
			If fD < fBest
				fBest = fD
				kPick = kWho
			EndIf
		EndIf
		i += 1
	EndWhile
	Return kPick
EndFunction

bool Function WillHe(Actor kWho)
	If kWho == None || kWho == PlayerRef
		Return false
	EndIf
	If kWho.IsDead() || kWho.IsChild() || !kWho.IsHostileToActor(PlayerRef)
		Return false
	EndIf
	Return PlayerFacing(kWho)
EndFunction

Function RepayTheDebt()
	If fAllyRest > 0.0
		fAllyRest -= 2.5
		Return
	EndIf
	If !PlayerRef.IsInCombat()
		Return
	EndIf
	int iChance = HatMan_AllyChance.GetValue() as int
	If Utility.RandomInt(1, 100) > iChance
		Return
	EndIf
	ObjectReference[] kAll = PlayerRef.FindAllReferencesWithKeyword(HatMan_Enemies, 2600.0)
	If kAll == None
		Return
	EndIf
	Actor kPick = Nearest(kAll)
	If kPick == None
		Return
	EndIf
	fAllyRest = 30.0
	MakeBodies()
	float fA = kPick.GetAngleZ()
	rReach.MoveTo(kPick, -72.0 * Math.sin(fA), -72.0 * Math.cos(fA), 0.0, false)
	Face(rReach, kPick)
	LightBehind(rReach)
	rReach.EnableNoWait()
	HatMan_SndStep.Play(rReach)
	HatMan_SndWhisper.Play(PlayerRef)
	Utility.Wait(0.9)
	HatMan_SndCatch.Play(rReach)
	HatMan_ImodFlash.Apply(0.6)
	If kPick.IsEssential() || kPick.GetValue(Health) > 900.0
		kPick.DamageValue(Health, 450.0)
	Else
		kPick.Kill(PlayerRef)
	EndIf
	rTip.MoveTo(rReach, 0.0, 0.0, 0.0, false)
	Face(rTip, PlayerRef)
	rTip.EnableNoWait()
	rReach.DisableNoWait()
	MsgAlly[iAlly % MsgAlly.Length].Show()
	iAlly += 1
	Utility.Wait(2.2)
	HatMan_SndLeave.Play(rTip)
	rTip.DisableNoWait()
	rLight.DisableNoWait()
EndFunction

; =============================================================
;  He was there first
; =============================================================
Function Places()
	Cell cHere = PlayerRef.GetParentCell()
	If cHere == DunwichBorers01
		Dunwich()
	ElseIf bDunwichFollow
		bDunwichFollow = false
		EndHaunt()
	EndIf
	If cHere == MuseumOfWitchcraft01
		If !bMuseum && !bMuseumDone
			Museum()
		ElseIf bMuseum && iTick % 4 == 0
			EvictTheTenant() ; in case it was only waiting to be switched on
		EndIf
	ElseIf bMuseum
		bMuseum = false
		bMuseumDone = true
		EndHaunt()
		MsgMuseumLeave.Show()
	EndIf
EndFunction

Function Dunwich()
{One sighting at each of the four stations, then he walks down with you. He is in the vision at the bottom, standing up.}
	MakeBodies()
	int i = 0
	While i < 4
		If !bStation[i]
			ObjectReference[] kNear = PlayerRef.FindAllReferencesOfType(DunwichStations[i], 850.0)
			If kNear != None && kNear.Length > 0
				bStation[i] = true
				ObjectReference rBody = rWatch
				If i % 2 == 1
					rBody = rTilt
				ElseIf i == 2
					rBody = rReach
				EndIf
				If rBody != rHim
					Glimpse(rBody, 420.0, -16.0 + i * 11.0, 1.4 + i * 0.4)
				EndIf
				MsgDunwich[i].Show()
				If i == 3 && !bHaunting
					bDunwichFollow = true
					StartHaunt()
					fCalm = 12.0
					HatMan_ImodUneasy.ApplyCrossFade(3.0)
					iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
					MsgDunwichFollow.Show()
				EndIf
				Return
			EndIf
		EndIf
		i += 1
	EndWhile
	If !bChamberSeen
		; the game switches this marker on while the past is showing in the ritual chamber
		ObjectReference rPast = Game.GetForm(0x0004924E) as ObjectReference
		If rPast != None
			If rPast.IsEnabled() && rPast.GetParentCell() == DunwichBorers01 && PlayerRef.GetDistance(rPast) < 3000.0
				bChamberSeen = true
				StandAhead(rTip, 360.0, 8.0)
				Settle(rTip)
				LightBehind(rTip)
				rTip.EnableNoWait()
				HatMan_SndHum.Play(rTip)
				MsgDunwichChamber.Show()
				int iWait = 0
				While iWait < 24 && rPast.IsEnabled()
					Utility.Wait(0.5)
					iWait += 1
				EndWhile
				HatMan_ImodFlash.Apply()
				rTip.DisableNoWait()
			EndIf
		EndIf
	EndIf
EndFunction

ObjectReference Function EvictTheTenant()
{Disables any living deathclaw in the building and says where it was. By keyword first, then by the exact record.}
	ObjectReference rSpot = Evict(PlayerRef.FindAllReferencesWithKeyword(ActorTypeDeathclaw, 9000.0))
	If rSpot == None
		rSpot = Evict(PlayerRef.FindAllReferencesOfType(MuseumTenant, 9000.0))
	EndIf
	Return rSpot
EndFunction

ObjectReference Function Evict(ObjectReference[] kAll)
	ObjectReference rSpot = None
	If kAll == None
		Return None
	EndIf
	int i = 0
	While i < kAll.Length
		Actor kBeast = kAll[i] as Actor
		If kBeast != None
			If !kBeast.IsDead() && kBeast.IsEnabled()
				rSpot = kBeast
				kBeast.Disable()
			EndIf
		EndIf
		i += 1
	EndWhile
	Return rSpot
EndFunction

Function Museum()
{Whatever was living upstairs is gone. He is standing where it stood.}
	iMuseumWait += 1
	ObjectReference rSpot = EvictTheTenant()
	If rSpot == None && iMuseumWait < 12
		Return ; give the place half a minute to load its tenant
	EndIf
	bMuseum = true
	EndHaunt()
	StartHaunt()
	If rSpot != None
		rWatch.StopTranslation()
		rWatch.MoveTo(rSpot, 0.0, 0.0, 0.0, false)
		rWatch.MoveToNearestNavmeshLocation()
		Face(rWatch, PlayerRef)
		Swap(rWatch)
		LightBehind(rWatch)
	EndIf
	fCalm = 10.0
	HatMan_ImodUneasy.ApplyCrossFade(4.0)
	iHauntInstance = HatMan_SndHaunt.Play(PlayerRef)
	MsgMuseum.Show()
EndFunction

; =============================================================
;  Sleep
; =============================================================
Event OnPlayerSleepStop(bool abInterrupted, ObjectReference akBed)
	If abInterrupted || !bStarted
		Return
	EndIf
	If bHaunting && !bMuseum
		int iGuard = 0
		While bBusy && iGuard < 40
			Utility.Wait(0.25)
			iGuard += 1
		EndWhile
		bBusy = true
		HoldPlayer()
		StandAhead(rWatch, 150.0)
		Swap(rWatch)
		LightBehind(rWatch)
		HatMan_SndWhisper.Play(PlayerRef)
		Utility.Wait(4.0)
		MsgBedside.Show()
		Leave()
		ReleasePlayer()
		bBusy = false
	ElseIf HatMan_Doses.GetValue() >= 2.0
		HatMan_Doses.SetValue(0.0)
		ImageSpaceModifier.RemoveCrossFade(4.0)
		MsgSleptItOff.Show()
	EndIf
EndEvent

; =============================================================
;  Gone, for certain values of gone
; =============================================================
Function Leave()
	HatMan_SndLeave.Play(PlayerRef)
	EndHaunt()
	MsgLeaves.Show()
EndFunction

Function Banish()
{The way out, from the holotape.}
	iPending = 0
	If bMuseum
		bMuseum = false
		bMuseumDone = true
	EndIf
	EndHaunt()
	ReleasePlayer()
	bBusy = false
EndFunction

Function EndHaunt()
	bHaunting = false
	HatMan_Doses.SetValue(0.0)
	iUnseen = 0
	If iHauntInstance > 0
		Sound.StopInstance(iHauntInstance)
		iHauntInstance = 0
	EndIf
	ImageSpaceModifier.RemoveCrossFade(4.0)
	If rHim != None
		rHim.StopTranslation()
		rHim.DisableNoWait(true)
		rHim = None
	EndIf
	If rLight != None
		rLight.DisableNoWait()
	EndIf
	int i = 0
	While i < iExtras
		rExtra[i].DisableNoWait(true)
		i += 1
	EndWhile
	iExtras = 0
EndFunction
