"""Offline daily story variants. Same corridor set; no external AI or paid API."""
from datetime import date
import random

# Each plot has six beats, translated together to preserve the same story.
PLOTS = [
{
"it": ("La porta che bussava", ["Elia si svegliò in un corridoio pieno di porte identiche.", "Da una porta arrivarono tre colpi. Elia si avvicinò lentamente.", "Aprì la porta. Dentro c'era una sedia sotto una lampada.", "La sedia si mosse da sola. I colpi ripresero alle sue spalle.", "Elia si voltò. Tutte le porte erano aperte e qualcuno lo fissava.", "I colpi arrivavano da dentro il suo petto. Ora era lui la porta."]),
"de": ("Die klopfende Tür", ["Elia erwachte in einem Flur voller gleicher Türen.", "Hinter einer Tür klopfte es dreimal. Elia ging langsam näher.", "Er öffnete die Tür. Drinnen stand ein Stuhl unter einer Lampe.", "Der Stuhl bewegte sich von allein. Hinter ihm klopfte es wieder.", "Elia drehte sich um. Alle Türen waren offen und jemand starrte ihn an.", "Das Klopfen kam aus seiner Brust. Jetzt war er selbst die Tür."]),
"hi": ("खटखटाता दरवाज़ा", ["एलिया एक जैसे दरवाज़ों वाले गलियारे में जागा।", "एक दरवाज़े के पीछे तीन बार खटखट हुई। एलिया धीरे से पास गया।", "उसने दरवाज़ा खोला। अंदर एक लैंप के नीचे कुर्सी थी।", "कुर्सी अपने आप हिली। उसके पीछे फिर खटखट हुई।", "एलिया मुड़ा। सारे दरवाज़े खुले थे और कोई उसे घूर रहा था।", "खटखट उसकी छाती के अंदर से आ रही थी। अब वह खुद दरवाज़ा था।"])
},
{
"it": ("La luce si spegne", ["Elia camminava in un corridoio dove tutte le porte erano uguali.", "Una lampada si spense. Poi si spense quella successiva, sempre più vicina.", "Aprì una porta e trovò una sedia illuminata da una luce rossa.", "Sulla sedia c'era una figura immobile. La lampada cominciò a tremare.", "Elia chiuse la porta. Nel corridoio non rimaneva che una luce.", "Quando si spense, una voce disse: adesso tocca a te illuminare la stanza."]),
"de": ("Das letzte Licht", ["Elia ging durch einen Flur mit lauter gleichen Türen.", "Eine Lampe erlosch. Dann die nächste, immer näher.", "Er öffnete eine Tür und sah einen Stuhl im roten Licht.", "Auf dem Stuhl saß eine reglose Gestalt. Die Lampe begann zu flackern.", "Elia schloss die Tür. Im Flur brannte nur noch ein Licht.", "Als es erlosch, sagte eine Stimme: Jetzt musst du den Raum erleuchten."]),
"hi": ("आखिरी रोशनी", ["एलिया एक गलियारे में चल रहा था जहाँ सारे दरवाज़े एक जैसे थे।", "एक लैंप बुझ गया। फिर अगला, और फिर अगला, उसके और पास।", "उसने एक दरवाज़ा खोला और लाल रोशनी में एक कुर्सी देखी।", "कुर्सी पर एक आकृति बैठी थी। लैंप टिमटिमाने लगा।", "एलिया ने दरवाज़ा बंद किया। गलियारे में सिर्फ एक रोशनी बची थी।", "वह बुझी तो एक आवाज़ बोली: अब कमरे को रोशन करने की बारी तुम्हारी है।"])
},
{
"it": ("Il riflesso nel corridoio", ["Elia si ritrovò in un corridoio senza finestre, davanti a sei porte.", "Da una stanza sentì i suoi passi, anche se lui era fermo.", "Aprì la porta. Una figura identica a lui sedeva sotto una lampada.", "La figura si alzò soltanto quando Elia chiuse gli occhi.", "Elia corse nel corridoio, ma la sua copia era già davanti a ogni porta.", "La copia sorrise. Stavolta fu Elia a dover imitare i suoi movimenti."]),
"de": ("Das Spiegelbild im Flur", ["Elia fand sich in einem fensterlosen Flur vor sechs Türen wieder.", "Aus einem Zimmer hörte er seine Schritte, obwohl er stillstand.", "Er öffnete die Tür. Eine Gestalt wie er saß unter einer Lampe.", "Die Gestalt stand erst auf, als Elia die Augen schloss.", "Elia rannte durch den Flur, doch sein Doppelgänger stand schon vor jeder Tür.", "Der Doppelgänger lächelte. Nun musste Elia seine Bewegungen nachahmen."]),
"hi": ("गलियारे की परछाईं", ["एलिया बिना खिड़कियों वाले गलियारे में छह दरवाज़ों के सामने था।", "वह खड़ा था, फिर भी एक कमरे से उसे अपने कदमों की आवाज़ सुनाई दी।", "उसने दरवाज़ा खोला। उसके जैसा कोई लैंप के नीचे बैठा था।", "जैसे ही एलिया ने आँखें बंद कीं, वह आकृति उठ खड़ी हुई।", "एलिया भागा, लेकिन उसकी नकल हर दरवाज़े के सामने पहले से खड़ी थी।", "नकल मुस्कुराई। अब एलिया को उसकी हर हरकत दोहरानी थी।"])
}
]

ENGLISH = [
("The Door That Knocked", ["Elia woke in a corridor full of identical doors.", "Three knocks came from a door. Elia slowly approached.", "He opened it. Inside stood a chair beneath a lamp.", "The chair moved by itself. The knocking resumed behind him.", "Elia turned. Every door was open and someone was staring at him.", "The knocking came from inside his chest. Now he was the door."]),
("The Last Light", ["Elia walked through a corridor of identical doors.", "A lamp went out. Then the next, closer each time.", "He opened a door and found a chair in red light.", "A motionless figure sat on the chair. The lamp flickered.", "Elia closed the door. Only one light remained in the corridor.", "When it went out, a voice said: now it is your turn to light the room."]),
("The Reflection in the Corridor", ["Elia found himself in a windowless corridor before six doors.", "He heard his own footsteps from a room, though he stood still.", "He opened the door. A figure identical to him sat under a lamp.", "The figure stood only when Elia closed his eyes.", "Elia ran, but his double was already waiting at every door.", "The double smiled. Now Elia had to copy his movements."])
]

def daily_story(language, day):
    stamp = date.fromisoformat(day)
    rng = random.Random(stamp.toordinal())
    index = rng.randrange(len(PLOTS))
    title, lines = ENGLISH[index] if language == "en" else PLOTS[index][language]
    return {"title": title, "scenes": [(line, "Blocky 3D horror corridor: " + line) for line in lines]}
