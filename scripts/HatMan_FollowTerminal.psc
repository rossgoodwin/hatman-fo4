Scriptname HatMan_FollowTerminal extends Terminal
{The follow-up file on Number Nineteen.}

HatMan_Quest Property HatMan Auto

Event OnMenuItemRun(int auiMenuItemID, ObjectReference akTerminalRef)
	If auiMenuItemID == 4
		HatMan.FoundNineteen()
	EndIf
EndEvent
