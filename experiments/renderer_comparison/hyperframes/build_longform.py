#!/usr/bin/env python3
"""Build a deterministic, data-driven four-minute horror story for HyperFrames."""
import json
from pathlib import Path

TITLE = "THE HOUSE THAT REMEMBERS"
SCENES = [
 ("EXT. RAINY STREET","street","wide","A lone streetlamp flickers above an empty road.","The house at the end of Briar Lane had been empty for twenty years.", "streetlamp","rain"),
 ("EXT. GATE","street","low","The iron gate slowly swings open by itself.","Tonight, its gate was waiting for me.", "gate","wind"),
 ("INT. FOYER","foyer","push","A wet footprint appears on the dusty floor.","I had not taken a single step inside.", "footprint","drip"),
 ("INT. HALLWAY","hall","tracking","A family portrait turns toward the camera.","Every photograph showed a different version of my face.", "portrait","wood_creak"),
 ("INT. KITCHEN","kitchen","close","A kettle begins to whistle in a cold kitchen.","The kettle was warm. The ashes beneath it were still hot.", "kettle","whistle"),
 ("INT. DINING ROOM","dining","orbit","A chair scrapes backward from the table.","One place had been set for someone who was not there.", "chair","scrape"),
 ("INT. STAIRS","stairs","tilt","A shadow crosses the upper landing.","Something upstairs knew I had arrived.", "shadow","thump"),
 ("INT. BEDROOM","bedroom","slow_push","The wardrobe door opens a fraction.","I heard my own voice whisper from the wardrobe.", "wardrobe","hinge"),
 ("INT. BATHROOM","bathroom","mirror","The mirror reflection moves a moment too late.","I raised my hand. The reflection waited.", "mirror","glass"),
 ("INT. STUDY","study","pan","A desk lamp reveals a page covered in fresh ink.","The page described everything I had done tonight.", "manuscript","pen"),
 ("INT. STUDY","study","macro","The ink forms a new sentence by itself.","Then the words began to describe what I would do next.", "ink","scratch"),
 ("INT. BASEMENT DOOR","stairs","low","Three knocks come from beneath the floor.","The basement door had been nailed shut from the outside.", "lock","knock"),
 ("INT. BASEMENT","basement","descent","A hanging bulb reveals a wall of old clocks.","Every clock had stopped at the same minute.", "clocks","electric"),
 ("INT. BASEMENT","basement","reveal","A child's drawing shows the house and a faceless visitor.","In the corner, a child had drawn me standing at the door.", "drawing","paper"),
 ("INT. BASEMENT","basement","close","A second shadow appears behind the narrator's shadow.","I was not alone. I had never been alone.", "shadow","breath"),
 ("INT. HALLWAY","hall","handheld","The hallway stretches impossibly far.","The way back had become longer than the house itself.", "doorway","rumble"),
 ("INT. FOYER","foyer","whip","The front door is gone; wallpaper covers the frame.","The exit had been erased.", "wallpaper","impact"),
 ("INT. KITCHEN","kitchen","dutch","Every cabinet door opens at once.","From every dark cupboard, someone whispered my name.", "cabinets","slam"),
 ("INT. BEDROOM","bedroom","push","The wardrobe is now wide open and completely black.","The voice inside sounded exactly like me. But older.", "wardrobe","low_growl"),
 ("INT. MIRROR ROOM","bathroom","mirror","The reflection remains still as the camera moves.","My reflection mouthed a warning I could not hear.", "mirror","heartbeat"),
 ("INT. STAIRS","stairs","upward","A tall silhouette waits at the top of the stairs.","It wore my coat. It stood with my posture.", "silhouette","footsteps"),
 ("INT. HALLWAY","hall","tracking","The silhouette advances while the lights die behind it.","I ran, but the footsteps stayed directly behind me.", "silhouette","footsteps"),
 ("INT. FOYER","foyer","close","A hand reaches toward the lens from the darkness.","The house did not want me dead. It wanted me to stay.", "hand","sting"),
 ("INT. EXT. STREET","street","pullback","The house is dark again; one upstairs window glows.","At dawn, the house was empty. And a new photograph hung in the hall.", "window","wind"),
]
def main():
    scenes=[]
    for i,(slug,env,shot,action,narration,prop,sfx) in enumerate(SCENES):
        scenes.append({"id":i+1,"start":i*10,"duration":10,"slug":slug,"environment":env,"shot":shot,"action":action,"narration":narration,"prop":prop,"sfx":sfx})
    data={"title":TITLE,"duration":240,"fps":30,"width":720,"height":1280,"scenes":scenes}
    out=Path("build/longform"); out.mkdir(parents=True,exist_ok=True)
    (out/"story.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    template=Path("experiments/renderer_comparison/hyperframes/longform_template.html").read_text(encoding="utf-8")
    html=template.replace("__STORY_JSON__",json.dumps(data,ensure_ascii=False,separators=(",",":")))
    (out/"index.html").write_text(html,encoding="utf-8")
    print(f"Built {len(scenes)} distinct scenes / {data['duration']} seconds")
if __name__=="__main__": main()
