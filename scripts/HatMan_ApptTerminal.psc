Scriptname HatMan_ApptTerminal extends Terminal
{The appointment holotape. Doubles as the settings menu.}

HatMan_Quest Property HatMan Auto
GlobalVariable Property HatMan_Threshold Auto

Event OnMenuItemRun(int auiMenuItemID, ObjectReference akTerminalRef)
	If auiMenuItemID == 1
		HatMan.HeardReminder()
	ElseIf auiMenuItemID == 2
		HatMan.KeepAppointment()
	ElseIf auiMenuItemID == 3
		HatMan_Threshold.SetValue(3.0)
	ElseIf auiMenuItemID == 4
		HatMan_Threshold.SetValue(5.0)
	ElseIf auiMenuItemID == 5
		HatMan_Threshold.SetValue(8.0)
	ElseIf auiMenuItemID == 6
		HatMan.Banish()
	EndIf
EndEvent
