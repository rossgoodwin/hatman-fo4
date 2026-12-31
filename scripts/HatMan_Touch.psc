Scriptname HatMan_Touch extends ObjectReference
{Doors and the spoon. iWhat: 0 leaves the clinic, 1 enters it, 2 is the last spoonful.}

HatMan_Quest Property HatMan Auto
int Property iWhat = 0 Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != HatMan.PlayerRef
		Return
	EndIf
	If iWhat == 0
		HatMan.Discharge()
	ElseIf iWhat == 1
		HatMan.EnterClinic()
	Else
		HatMan.LastSpoonful()
	EndIf
EndEvent
