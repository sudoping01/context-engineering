"""The whole video in one file. Copy to script.py and edit. One entry per scene:
id, chapter label ("" = title card), narration, clips.
clips = [(take, from_s, to_s)] or, for a card, ("Title", "Subtitle"). Seconds are counted from the first mark of the take."""
VOICE="Kore"; TITLE="create-a-project"; HOST="demo-machine"   # HOST: title of the terminal window
SAY=[
("intro","","In this video, we create a project and send the first data.",("Create a project","From an empty account to live data")),
("create","1. Create the project","First, open Projects, and press New project. Give it a name you will recognise.",[("p1",0,14)]),
("outro","","That is it. You can find every step in writing in the documentation. Thank you for watching.",("Your project is ready","docs.example.com")),
]
# what the voice says -> what the captions show
CAPTIONS={"example dot com":"example.com"}
# extra hiding inside the pictures: take, from_s, to_s, (x0,y0,x1,y1) in pixels of the take
BLUR=[]
