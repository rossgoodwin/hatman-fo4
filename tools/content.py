"""Every word in the mod. (text, is_box, buttons, title)"""
N=lambda t:(t,False,[],'');BX=lambda t,b=('Continue',),ti='':(t,True,list(b),ti)
MSG={
'Welcome':N('Someone has left cough syrup in your pocket. And a holotape with your number on it.'),
'Dose1':N('Someone tall just stepped out of sight.'),
'Dose2':N('Your mouth is dry. The shadows here are the wrong length.'),
'Dose3':N('You no longer have a cough. You did not have a cough.'),
'Dose4':N('Cherry. Now stronger.'),
'Arrive':BX('The Geiger counter stops. So does everything else.\n\nHe is standing in front of you. He is too tall, and he is wearing a hat, and he has been here for some time.\n\nHe is waiting to see what you will do.',['Look away.','Do not look away.','Say hello.','Compliment the hat.'],'The Hat Man'),
'Reply0':BX('You look away.\n\nHe was hoping you would do that.'),
'Reply1':BX('You hold his gaze for as long as you can.\n\nHe does not need to blink. You do.'),
'Reply2':BX('"Hello," you say.\n\nBehind the stitching, something tries to shape the word back. It has not had much practice.'),
'Reply3':BX('He touches the brim, once.\n\nIt is the worst thing that has ever happened to you.\n\nHe will remember that you were polite.'),
'Stalk0':N('He only moves when you are not looking.'),
'Stalk1':N('You can hear someone counting your breaths.'),
'Stalk2':N('The bottle said one teaspoon.'),
'Stalk3':N('No one else seems to see him. They will not stand near you, either.'),
'Stalk4':N('You could sleep. He would like it if you slept.'),
'Stalk5':N('Somebody is humming. You used to know the words.'),
'Another':N('There are %.0f of them now.'),
'Caught':BX('You do not remember sitting down.\n\nThree hours are gone. Your throat hurts from a sound you have no memory of making.\n\nHe is across the way, straightening his hat.'),
'CaughtAgain':BX('That is %.0f times now.\n\nHe has started to fold your sleeves down for you afterward. You wish he would stop.'),
'Admitted':BX('You wake in a bed that is too short for you.\n\nThe pillow has a hat on it. The tag on the bed frame says No. 19. The handwriting on the tag is yours, but younger.\n\nSomewhere further in, people are singing to him.',ti='Quiet Night Study, Sublevel B'),
'Appointment':BX('You close your eyes and count to five.\n\nWhen you open them there is linoleum.',ti='Quiet Night Study, Sublevel B'),
'NotNow':N('The Doctor does not see patients during a fight.'),
'DoorHome':N('In Sanctuary, there is a new door. It is not attached to anything.'),
'Bedside':BX('You wake.\n\nHe is at the foot of the bed. From the marks on the floor, he did not move all night.\n\nHe pulls the blanket straight.'),
'Leaves':BX('He tips his hat and steps backward into a corner that is not deep enough to hold him.\n\nThe room is only a room again. You do not have a cough.'),
'SleptItOff':N('You sleep it off. The corner is only a corner.'),
'Host':BX('It is very bitter, and then it is cherry, and then you are six years old and it is two in the morning.\n\nYou remember this room. You remember which board creaks. You remember that you were never once frightened of him. That was what the doctors wrote down.\n\nHe is at the foot of the bed. He has been keeping your place.',['Say thank you.','Ask what he wants.','Compliment the hat.','Say nothing. Scoot over.'],'Bedtime'),
'HostReply0':BX('Nobody has ever said that to him.\n\nHe does not know where to put his hands.'),
'HostReply1':BX('He thinks about it.\n\nHe points at the crayon drawings, one at a time, until he gets to you.'),
'HostReply2':BX('He takes it off.\n\nYou had always assumed there would be more of him underneath.\n\nHe holds it out to you.'),
'HostReply3':BX('The mattress does not move when he sits.\n\nHe hums the one you used to know the words to. You still know the words.'),
'Friend':BX('He leaves you his hat. He has another. He has always had another.\n\nHe owes you a good night, and he has decided to repay it. When you are fighting for your life, look behind whoever you are fighting.\n\nHe will still come if you drink five. That was never personal.',ti='Discharged'),
'Ally0':N('He tips his hat.'),
'Ally1':N('They never look behind them.'),
'Ally2':N('He folds their sleeves down. It is a kindness.'),
'Dunwich0':N('Station 1. The night shift had a cough.'),
'Dunwich1':N('Station 2. All the lamps lean away from him.'),
'Dunwich2':N('Station 3. He is pointing down.'),
'Dunwich3':N('Station 4. He was here before the hole was.'),
'DunwichChamber':N('Everyone else in the room is kneeling. He tips his hat. It is not to you.'),
'DunwichFollow':N('He is coming down with you.'),
'Museum':N('Upstairs, something very large stops breathing. Something tall has not started.'),
'MuseumSeen':N('You were told there was a monster in here. There was. He moved it.'),
'MuseumLeave':N('Nothing followed you out. That is the part that bothers you.'),
}
W='\r\n'
def P(*a):return '\r\n\r\n'.join(a)
# ---- terminals: name -> (title, header, welcome, [(menu text, body)])
H='MERRIWEATHER PEDIATRIC (TM) CLINICAL NETWORK'
TERM={
'TermDesk':('Reception Terminal',H,P('QUIET NIGHT STUDY  /  FRONT DESK','Welcome! Please take a hat.'),[
 ('Notice to Parents',P('Thank you for enrolling your child in the Quiet Night Study.','Your child will receive one teaspoon of Hush-a-Bye at bedtime and a hot breakfast. In return, Merriweather Pediatric will cure the cough, and you will sleep.','Children may mention a visitor. This is a sign that the medicine is working. Please do not describe the visitor to other parents. We have found that they already know what he looks like.')),
 ('Visiting Hours',P('Parents: Sundays, 2 to 4.','Siblings: not at this time.','Him: we have asked, and he is not on the list, and the list keeps having him on it.')),
 ('Lost Property',P('1 stuffed bear (one eye).','1 left shoe, child\'s size 11.','46 hats, black, gentleman\'s, very large. Not ours. We throw them out on Fridays. There were 46 again this morning.')),
 ('Commercial Accounts',P('DUNWICH BORERS LLC. Forty cases monthly, for the night shift. They say it is for the dust. Reorders have doubled since Station 4 opened.','MUSEUM OF WITCHCRAFT, SALEM. One case. The curator says visitors to the upper floor develop a cough, and that something up there has been moving the exhibits so that they face the stairs.','VAULT-TEC CORP. Sample pack only. Request for our patient files was DENIED. Second request was approved by somebody. Nobody here will say who.')),
 ('Fire Drill',P('In the event of an alarm, children are to hold hands and follow the nurse.','If there is one more pair of hands than there are children, do not stop the line to work out whose.')),
]),
'TermNurse':('Night Desk Terminal',H,P('NIGHT DESK  /  O. PYM, R.N.','Ten beds. Ten children. Count them once.'),[
 ('Night 1',P('All ten took the spoon without a fuss. Cherry goes down easy. Coughing stopped by 9:15. You could hear the clock.','No. 7 asked me to say goodnight to the man as well. I said goodnight to the corner. Everybody laughed.')),
 ('Night 4',P('Eight of ten now say goodnight to the corner.','I asked them to draw him so we could all have a look. I gave them different colors. They all asked for the black.','I put the drawings up. Dr. Crane took them down, looked at them side by side for a long time, and put them back up in order of height.')),
 ('Night 9',P('No. 4 would not sleep because he was standing on her side. I moved her to the other side of the ward. She thanked me and said now he could see the window.','I have stopped sitting with my back to the beds.')),
 ('Night 11',P('Counted them twice tonight, which I tell everyone not to do.','Eleven.')),
 ('Night 15: No. 19',P('Nineteen is the odd one. The others hide under the blanket. Nineteen scoots over.','I asked why. "He\'s been standing up all night," said Nineteen. "He must be tired."','I wrote that down for Dr. Crane. Then I went and stood in the hall for a while.')),
 ('Night 16',P('Mr. Fisk wants to know what happens at two teaspoons.','I told him what the label says. He told me who prints the label.')),
 ('Unsent',P('To whoever has the desk after me:','He does not hurt them. I want that written somewhere. In all those nights he never touched one of them, except to fix a blanket.','It is only the grown-ups he follows home.')),
]),
'TermDoctor':('Dr. Crane\'s Terminal',H,P('DISPENSARY  /  DR. A. CRANE','Private. Mr. Fisk, this means you.'),[
 ('Formula 5',P('The active compound suppresses the cough reflex by quieting a part of the brain that is always, very faintly, checking whether there is somebody in the room.','I had assumed that when you quiet that part, the patient stops checking.','It appears to be the other way round. It is the part that tells us there is nobody there.')),
 ('Dose Curve',P('ONE:   Cough resolves.','TWO:   Dry mouth. Patient reports long shadows.','THREE: Patient greets someone.','FOUR:  Patient moves over to make room.','FIVE:  We do not discuss five.','The curve is the same at every site. So is the hat.')),
 ('Interview, No. 4',P('Q. What does he do?','A. He counts us.','Q. Why does he count you?','A. In case there\'s one missing.','Q. And if there is one missing?','A. (Child looks at interviewer.) Then he\'d have to go and get somebody.')),
 ('Interview, No. 7',P('Q. Can you draw where he lives?','A. (Draws a hole.)','Q. Is that a well?','A. It\'s where the diggers are. He was there first. They\'re going to dig right into his house.','Q. Does he live anywhere else?','A. Salem. Upstairs. There\'s going to be a lizard there but it won\'t like it.','Q. A lizard?','A. (Child declines to elaborate.)')),
 ('Interview, No. 19',P('Q. Are you afraid of him?','A. No.','Q. The other children are.','A. They look at him wrong. You have to look at him like he\'s allowed.','Q. What does he want?','A. He wants to be asked to stay.','Recommend No. 19 for long-term follow-up. Decades, if we have them.')),
 ('Concerning the Hat',P('We removed every hat from the building. By morning there were forty-six.','We burned them. The smoke came down the vent in the shape you would expect.','I have started leaving mine on the pillow like the children do. It seems to be only polite.')),
 ('Last Entry',P('Fisk went up to five himself, to prove it was harmless. He was gone for three hours and came back very neat. Someone had folded his sleeves down.','He has signed the closure order. The children go home on Friday with a hat each. I counted the bus as it left.','There was one seat too many, and it was taken.')),
]),
'TermFollow':('Follow-Up: No. 19',H,P('LONG-TERM FOLLOW-UP  /  SUBJECT No. 19','PLAYBACK COPY. Property of the Brim.'),[
 ('Age 9',P('Healthy. No cough. Sleeps on one side of the bed.')),
 ('Age 17',P('Healthy. Does not recall the study. Holds doors open for slightly too long.')),
 ('Age 26',P('Married. The spouse mentioned to our caller that No. 19 says goodnight twice.')),
 ('October 2077',P('No. 19 has moved with spouse and infant son to SANCTUARY HILLS, outside Concord.','A Vault-Tec representative has been to the house. We have asked Vault-Tec to keep the family together and to keep the file with them. They were very interested in anyone who could lie still for a long time without being afraid of what was standing over them.','If you are listening to this, you are not in trouble. Your bed is still made.')),
 ('Added Later',P('(A different voice, close to the microphone. It is mostly breath. It seems to be trying to read the date.)')),
]),
}
# holotape menu: (id, text, response)
APPT=('Appointment Reminder: No. 19',H,P('APPOINTMENT REMINDER  /  PATIENT No. 19','You are 224 years overdue. The Doctor is in.'),[
 ('Listen to Message',P('"Hello! This is Merriweather Pediatric, calling for Number Nineteen. We have you down for a follow-up.','"Please take your Hush-a-Bye before you come. One teaspoon is plenty. If you find that you have taken five, there is no need to call ahead. He will bring you.','"Wear something warm. Bring a hat if you have one. If you do not have one, that is all right."')),
 ('Keep My Appointment (go to the clinic now)','Close your Pip-Boy, close your eyes, and count to five.'),
 ('He Arrives After THREE Doses','Noted. Bold.'),
 ('He Arrives After FIVE Doses (standard)','Noted. We do not discuss five.'),
 ('He Arrives After EIGHT Doses','Noted. You must have quite a cough.'),
 ('Make Him Leave','He is putting on his other hat.'),
 ('About Him',P('He moves only when you are not looking. Watching him slows him down. It does not stop him.','He leaves after you sleep. You will not enjoy the waking.','He has been seen at DUNWICH BORERS and at the MUSEUM OF WITCHCRAFT. He is not visiting. He was there first.')),
])
NOTE={
'Note1':('Sign-In Sheet','''RAIDERS SIGN IN HERE

(this is what the sheet says now)

Skeeve ........ came for the chems
Big Lorna ..... came for the chems
Tooth ......... came for the chems
Skeeve ........ came for Him
Big Lorna ..... came for Him
Tooth ......... came for Him

HATS ON INDOORS. That is the whole religion so far.'''),
'Note2':('Brim Catechism','''Who is tall?
HE IS TALL.

Who wears it?
HE WEARS IT.

What is under it?
WE DO NOT ASK WHAT IS UNDER IT.

How many spoons?
FIVE SPOONS.

And then?
And then Tooth fell over, but he fell over SMILING.'''),
'Note3':('Child\'s Letter','''Dear Mom

I am fine. The food is ok. I have a hat now.

The man says I can keep it. Not the doctor man. The other one.

He doesnt talk but he is good at listning. When I told him about the dog he sat down on the floor.

Nineteen is my frend and says you just have to scoot over.

Can I come home on Friday. He says he will come too if thats ok. He doesnt eat much.

Love, David'''),
'Note4':('Recipe on a Hush-a-Bye Label','''cook it like the old doc did

2 antiseptic
1 glass
1 of the dead flowers
sugar if you got it

DONT double it
DONT double it
DONT DOUBLE IT

(in a different hand)
we doubled it'''),
'Note5':('Sermon, Unfinished','''Brothers and sisters of the Brim!

There is a Bed at the end of this place and it is not for us. I tried to lie in it. He stood there and looked at the tag.

NINETEEN. That is who it is for.

So we keep the candles lit and the hats on and we wait for Nineteen, and when Nineteen comes we will

(the rest of the page is one line, drawn over and over, the shape of a hat)'''),
}
LOAD={'Load1':'Hush-a-Bye Children\'s Cough Syrup relieves cough, cold and the feeling that you are alone in the room.',
'Load2':'The Hat Man moves only when he is not being watched. If you are watching him, he moves slowly.',
'Load3':'The raiders who call themselves the Brim wear their hats indoors. That is the whole religion so far.',
'Load4':'The Hat Man will not leave until you have slept. He waits until you wake up to do it.',
'Load5':'Sanctuary Hills was in the catchment area for the Quiet Night Study.'}
OBJ={10:'Play the Appointment Reminder holotape',20:'Keep your appointment (use the holotape, or drink five doses)',30:'Find out who Number Nineteen is',40:'Take your last spoonful'}
if __name__=='__main__':
    import re;bad=[]
    for k,(t,b,bt,ti) in MSG.items():
        if not b and len(t)>110:bad.append((k,len(t)))
        if b and len(t)>620:bad.append((k,len(t)))
    print('long:',bad,'| words',sum(len(str(x).split()) for x in(MSG,TERM,APPT,NOTE)));t=str((MSG,TERM,APPT,NOTE,LOAD));print('non-cp1252:',[c for c in t if ord(c)>127])
