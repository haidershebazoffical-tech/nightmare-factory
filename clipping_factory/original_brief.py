"""Motif-specific original horror seeds; source metadata is used only for genre classification."""
from __future__ import annotations
import hashlib, re
from dataclasses import asdict, dataclass
from typing import Mapping
from .discovery import VideoCandidate, validate_candidate

@dataclass(frozen=True)
class OriginalBrief:
    source_url: str
    source_creator: str
    source_handle: str
    inspiration_credit: str
    motif: str
    original_title: str
    premise: str
    languages: Mapping[str, dict[str, str]]
    originality_note: str = ("Original concept from a broad genre motif only. Never copy source dialogue, "
                             "characters, scenes, shot sequence, or distinctive plot.")
    def to_dict(self) -> dict:
        return asdict(self)

# locale -> (title, premise, localized genre label)
FAMILIES = {
"forbidden_rule": {
"it":("Il Corridoio delle Tre Regole","In un collegio isolato, ogni notte gli altoparlanti annunciano tre regole nuove. Chi ne infrange una viene cancellato dai ricordi di tutti. Una studentessa trova una quarta regola scritta con la propria calligrafia: il sistema sta imparando a prevedere le sue scelte.","horror delle regole"),
"en":("The Hallway of Three Rules","At an isolated boarding school, speakers announce three new rules every night. Anyone who breaks one is erased from everyone's memory. A student finds a fourth rule in her own handwriting and realizes the system is learning to predict her choices.","rule-based horror"),
"de":("Der Flur der drei Regeln","In einem abgelegenen Internat verkünden Lautsprecher jede Nacht drei neue Regeln. Wer eine bricht, wird aus den Erinnerungen aller gelöscht. Eine Schülerin entdeckt eine vierte Regel in ihrer Handschrift und merkt, dass das System ihre Entscheidungen vorhersagt.","Regel-Horror"),
"hi":("तीन नियमों वाला गलियारा","एक सुनसान छात्रावास में हर रात तीन नए नियम सुनाए जाते हैं। नियम तोड़ने वाला सबकी यादों से मिट जाता है। एक छात्रा को अपनी लिखावट में चौथा नियम मिलता है और उसे पता चलता है कि कोई उसकी अगली चाल पहले से जानता है।","नियमों पर आधारित डरावनी कहानी")},
"identity_mystery":{
"it":("Il Vicino con la Mia Voce","Un ragazzo riceve ogni sera una chiamata dal proprio numero. La voce descrive un giorno che lui non ha ancora vissuto. Una registrazione lo sente parlare in una casa vuota: qualcuno sta vivendo la sua vita con ore di anticipo.","mistero d'identità"),
"en":("The Neighbor With My Voice","A teenager receives a nightly call from his own number. The caller describes a day he has not lived yet. A recording captures his voice inside an empty house: someone is rehearsing his life hours ahead of him.","identity mystery"),
"de":("Der Nachbar mit meiner Stimme","Ein Jugendlicher erhält jeden Abend einen Anruf von seiner eigenen Nummer. Die Stimme beschreibt einen Tag, den er noch nicht erlebt hat. Eine Aufnahme zeigt ihn in einem leeren Haus: Jemand spielt sein Leben Stunden im Voraus nach.","Identitätsrätsel"),
"hi":("मेरी आवाज़ वाला पड़ोसी","एक किशोर को हर रात अपने ही नंबर से फोन आता है। आवाज़ उस दिन की बातें बताती है जो उसने अभी जिया नहीं। खाली घर की रिकॉर्डिंग में उसकी आवाज़ सुनाई देती है: कोई उससे कुछ घंटे आगे उसकी ज़िंदगी जी रहा है।","पहचान का रहस्य")},
"time_anomaly":{
"it":("La Fermata delle 03:17","Un autobus vuoto arriva ogni notte alla stessa fermata alle 03:17. Il display mostra destinazioni scomparse. Una ragazza sale per recuperare lo zaino del fratello e scopre che ogni fermata ruba un ricordo ai passeggeri.","anomalia temporale"),
"en":("The 3:17 Bus Stop","An empty bus arrives at the same stop every night at 3:17. Its display lists places that no longer exist. A girl boards to retrieve her brother's backpack and discovers that every stop takes a memory from its passengers.","time anomaly"),
"de":("Die Haltestelle um 3:17","Jede Nacht hält um 3:17 Uhr derselbe leere Bus. Auf der Anzeige stehen Orte, die es nicht mehr gibt. Ein Mädchen steigt ein, um den Rucksack ihres Bruders zu holen, und entdeckt, dass jede Station den Fahrgästen eine Erinnerung nimmt.","Zeit-Anomalie"),
"hi":("रात 3:17 की बस","हर रात 3:17 बजे एक खाली बस उसी स्टॉप पर आती है। उसके बोर्ड पर ऐसे स्थान हैं जो अब मौजूद नहीं। एक लड़की अपने भाई का बैग लेने चढ़ती है और जानती है कि हर स्टॉप पर यात्रियों की एक याद छिन जाती है।","समय का रहस्य")},
"haunted_place":{
"it":("La Piscina Senza Fondo","Un centro sportivo abbandonato riapre per una notte dopo vent'anni. L'acqua riflette una stanza che non esiste sopra la superficie. Il custode sente bussare dal fondo e trova impronte bagnate che terminano alle sue spalle.","luogo infestato"),
"en":("The Bottomless Pool","An abandoned sports center opens for one night after twenty years. The pool reflects a room that exists nowhere above the water. A caretaker hears knocking from below and finds wet footprints ending right behind him.","haunted place"),
"de":("Das Becken ohne Boden","Nach zwanzig Jahren öffnet ein verlassenes Sportzentrum für eine Nacht. Im Wasser spiegelt sich ein Raum, den es oberhalb der Oberfläche nicht gibt. Ein Hausmeister hört Klopfen aus der Tiefe und entdeckt nasse Fußspuren direkt hinter sich.","verfluchter Ort"),
"hi":("बिना तल वाला पूल","बीस साल बाद एक बंद खेल केंद्र एक रात के लिए खुलता है। पानी में ऐसी जगह दिखती है जो ऊपर कहीं मौजूद नहीं। चौकीदार को नीचे से दस्तक सुनाई देती है और गीले पैरों के निशान उसके पीछे आकर रुक जाते हैं।","भुतहा जगह")},
"creature_threat":{
"it":("La Creatura che Si Ferma alla Luce","Durante un blackout, una famiglia scopre che una creatura attraversa il quartiere solo al buio. Non attacca: lascia un piccolo oggetto davanti a ogni casa. Al mattino ogni oggetto appartiene a qualcuno che nessuno ricorda.","minaccia mostruosa"),
"en":("The Thing That Stops at the Light","During a blackout, a family learns that a creature crosses their neighborhood only in total darkness. It never attacks; it leaves a small object outside each home. By morning, every object belongs to someone no one remembers.","creature threat"),
"de":("Das Wesen vor dem Licht","Bei einem Stromausfall entdeckt eine Familie, dass ein Wesen nur in völliger Dunkelheit durch ihr Viertel geht. Es greift niemanden an, sondern legt vor jedes Haus einen Gegenstand. Am Morgen gehört jeder Gegenstand einer Person, an die sich niemand erinnert.","Kreaturen-Bedrohung"),
"hi":("अंधेरे में आने वाला जीव","बिजली जाने पर एक परिवार जानता है कि एक अजीब जीव केवल पूरे अंधेरे में मोहल्ले से गुजरता है। वह हमला नहीं करता, हर दरवाज़े पर एक चीज़ रखता है। सुबह हर चीज़ ऐसे व्यक्ति की होती है जिसे कोई याद नहीं कर पाता।","राक्षसी खतरा")},
"town_secret":{
"it":("La Mappa delle Case Vuote","In una cittadina, ogni nuova casa ha una finestra in più rispetto al progetto. Un giovane cartografo nota che quelle finestre formano una mappa dall'alto, diretta verso un isolato che tutti attraversano ma nessuno sa descrivere.","segreto della città"),
"en":("The Map of Empty Houses","In a small town, every new house has one extra window missing from its plans. A young mapmaker notices that the windows form a map from above, pointing to a block everyone walks through but no one can describe.","town secret"),
"de":("Die Karte der leeren Häuser","In einer Kleinstadt hat jedes neue Haus ein zusätzliches Fenster, das in keinem Bauplan steht. Ein junger Kartograf erkennt, dass die Fenster von oben eine Karte bilden, die zu einer Straße führt, durch die alle gehen, die aber niemand beschreiben kann.","Geheimnis der Stadt"),
"hi":("खाली घरों का नक्शा","एक छोटे शहर में हर नए घर में नक्शे से एक अतिरिक्त खिड़की होती है। एक युवा नक्शानवीस देखता है कि ऊपर से ये खिड़कियाँ नक्शा बनाती हैं, जो ऐसी गली तक पहुँचता है जहाँ सब जाते हैं, पर कोई उसका वर्णन नहीं कर पाता।","शहर का रहस्य")},
"psychological_mystery":{
"it":("La Stanza che Dimentica","Una ragazza trova una stanza in casa che cambia quando chiude gli occhi. Gli oggetti appartengono a sconosciuti e contengono biglietti che descrivono decisioni che lei prenderà il giorno dopo.","mistero psicologico"),
"en":("The Room That Forgets","A girl discovers a room in her home that changes whenever she closes her eyes. Its objects belong to strangers, yet each contains a note describing a decision she will make the following day.","psychological mystery"),
"de":("Das Zimmer, das vergisst","Ein Mädchen entdeckt einen Raum, der sich verändert, sobald sie die Augen schließt. Die Gegenstände gehören Fremden, doch jeder enthält eine Notiz über eine Entscheidung, die sie am nächsten Tag treffen wird.","psychologisches Rätsel"),
"hi":("भूल जाने वाला कमरा","एक लड़की को अपने घर में ऐसा कमरा मिलता है जो उसकी आँखें बंद करते ही बदल जाता है। वहाँ की चीज़ें अनजान लोगों की हैं, लेकिन हर चीज़ में अगले दिन उसके फैसले की पर्ची रखी है।","मनोवैज्ञानिक रहस्य")}
}
# Keywords are authored per language. Specific motifs are checked in a stable
# priority order so generic words such as "town" do not mask a clearer signal.
TERMS = {
"forbidden_rule": (
    "forbidden","must not","never","not allowed","rule you must follow",
    "vietato","non devi","non bisogna","regola","proibito",
    "verboten","du darfst nicht","darf nicht","regel","verbot",
    "मना है","नियम मत तोड़ो","नियम तोड़ना","निषिद्ध","नियम"
),
"identity_mystery": (
    "copy","double","impostor","identity","doppelganger","clone",
    "sosia","duplicato","impostore","identità","gemello",
    "doppelgänger","doppel","betrüger","identität","zwilling",
    "हमशक्ल","नकली","दूसरा रूप","पहचान","जुड़वाँ"
),
"time_anomaly": (
    "time loop","time travel","time","midnight","clock","tomorrow","yesterday",
    "viaggio nel tempo","ciclo temporale","orologio","mezzanotte","domani","ieri",
    "zeitschleife","zeitreise","uhr","mitternacht","morgen","gestern",
    "समय चक्र","समय यात्रा","घड़ी","आधी रात","कल","समय"
),
"haunted_place": (
    "haunted","ghost","spirit","fantasma","infestato","luogo infestato",
    "geist","gespenst","spuk","heimgesucht","verflucht",
    "भूत","प्रेत","आत्मा","भुतहा","प्रेतवाधित"
),
"creature_threat": (
    "monster","creature","beast","creepy","mostro","creatura","bestia",
    "monster","kreatur","wesen","bestie","ungeheuer",
    "राक्षस","जीव","दानव","प्राणी","दरिंदा"
),
"town_secret": (
    "town secret","secret village","secret town","town","village","city",
    "segreto della città","paese","villaggio","città",
    "stadtgeheimnis","geheime stadt","dorf","stadt","gemeinde",
    "शहर का रहस्य","गाँव","शहर","कस्बा","नगर"
)}

def _motif(candidate: VideoCandidate) -> str:
    text = f" {candidate.title} {candidate.description} ".casefold()
    for motif, terms in TERMS.items():
        if any(re.search(r"(?<!\\w)" + re.escape(term.casefold()) + r"(?!\\w)", text) for term in terms):
            return motif
    return "psychological_mystery"

def _credit(candidate: VideoCandidate) -> str:
    handle=candidate.handle.strip()
    creator=candidate.creator.strip()
    if handle: return "Inspired by "+(handle if handle.startswith("@") else "@"+handle)
    return "Inspired by "+creator if creator else ""

def build_original_brief(candidate: VideoCandidate) -> OriginalBrief:
    validate_candidate(candidate)
    motif=_motif(candidate)
    family=FAMILIES[motif]
    localized={lang:{"title":v[0],"premise":v[1],"motif":v[2]} for lang,v in family.items()}
    digest=hashlib.sha256(candidate.url.encode("utf-8")).hexdigest()[:10]
    return OriginalBrief(candidate.url,candidate.creator,candidate.handle,_credit(candidate),motif,
                         f"{localized['en']['title']} [{digest}]",localized["en"]["premise"],localized)
