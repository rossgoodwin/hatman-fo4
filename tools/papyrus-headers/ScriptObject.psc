Scriptname ScriptObject Native Hidden
Function StartTimer(float afInterval, int aiTimerID = 0) native
Function CancelTimer(int aiTimerID = 0) native
Function StartTimerGameTime(float afInterval, int aiTimerID = 0) native
Function RegisterForPlayerSleep() native
Function UnregisterForPlayerSleep() native
Event OnInit()
EndEvent
Event OnTimer(int aiTimerID)
EndEvent
Event OnTimerGameTime(int aiTimerID)
EndEvent
Event OnPlayerSleepStop(bool abInterrupted, ObjectReference akBed)
EndEvent
