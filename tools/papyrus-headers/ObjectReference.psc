Scriptname ObjectReference extends Form Native Hidden
float Function GetPositionX() native
float Function GetPositionY() native
float Function GetPositionZ() native
float Function GetAngleZ() native
float Function GetDistance(ObjectReference akOther) native
float Function GetHeadingAngle(ObjectReference akOther) native
Cell Function GetParentCell() native
WorldSpace Function GetWorldSpace() native
bool Function Is3DLoaded() native
bool Function IsDisabled() native
bool Function IsEnabled() native
Function EnableNoWait(bool abFadeIn = false) native
Function Disable(bool abFadeOut = false) native
Function DisableNoWait(bool abFadeOut = false) native
Function MoveTo(ObjectReference akTarget, float afXOffset = 0.0, float afYOffset = 0.0, float afZOffset = 0.0, bool abMatchRotation = true) native
Function MoveToNearestNavmeshLocation() native
Function SetAngle(float afXAngle, float afYAngle, float afZAngle) native
Function StopTranslation() native
Function TranslateTo(float afX, float afY, float afZ, float afXAngle, float afYAngle, float afZAngle, float afSpeed, float afMaxRotationSpeed = 0.0) native
ObjectReference Function PlaceAtMe(Form akFormToPlace, int aiCount = 1, bool abForcePersist = false, bool abInitiallyDisabled = false, bool abDeleteWhenAble = true) native
Function AddItem(Form akItemToAdd, int aiCount = 1, bool abSilent = false) native
int Function GetItemCount(Form akItem = None) native
float Function GetValue(ActorValue akAV) native
float Function GetBaseValue(ActorValue akAV) native
Function DamageValue(ActorValue akAV, float afDamage) native
Function RestoreValue(ActorValue akAV, float afAmount) native
bool Function HasDirectLOS(ObjectReference akTarget, string asSourceNode = "", string asTargetNode = "") native
ObjectReference[] Function FindAllReferencesWithKeyword(Form akKeywordOrList, float afRadius) native
ObjectReference[] Function FindAllReferencesOfType(Form akObjectOrList, float afRadius) native
Event OnActivate(ObjectReference akActionRef)
EndEvent
