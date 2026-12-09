"""Listening bank, batch 1: completes the first full mock (Part A 13-30, one more Part C talk)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shuffle import shuffle_q
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def L(*pairs): return [{"speaker": s, "text": t} for s, t in pairs]
def q(qid, prompt, options, answer, skill, explanation):
    return {"id": qid, "prompt": prompt, "options": options, "answer": answer, "skill": skill, "explanation": explanation}
A = [
 (L(("M","Could you lend me your notes from Monday's lecture?"),("W","I would if I hadn't left my notebook on the bus.")), "What does the woman mean?",
  ["She cannot lend her notes", "She will bring the notes on Monday", "She took the bus to the lecture", "She did not attend the lecture"], 0, "conditional", "'I would if I hadn't left it' means she lost the notebook, so she can't lend it."),
 (L(("W","I'm exhausted. I've been studying since six this morning."),("M","Why not call it a day?")), "What does the man suggest?",
  ["Calling a classmate", "Stopping for today", "Studying until evening", "Waking up earlier tomorrow"], 1, "idiom", "'Call it a day' means stop working for the day."),
 (L(("M","Did you enjoy the concert last night?"),("W","It couldn't have been better.")), "What does the woman mean?",
  ["The concert was excellent", "The concert was canceled", "She could not attend", "She expected it to be better"], 0, "negative comparison", "'Couldn't have been better' is strong praise: it was the best possible."),
 (L(("W","Professor Hall's exam was much easier than I expected."),("M","Not for me. I hardly finished half of it.")), "What does the man imply?",
  ["He also found the exam easy", "He found the exam difficult", "He finished early", "He did not take the exam"], 1, "implied meaning", "'Not for me' disagrees, and finishing only half shows it was hard for him."),
 (L(("M","The library closes at nine tonight, right?"),("W","Normally, but during finals week it stays open until midnight.")), "What does the woman say about the library?",
  ["It is closed this week", "It closes earlier during finals", "It has longer hours now", "It opens at midnight"], 2, "detail", "During finals week it stays open until midnight, later than usual."),
 (L(("W","I can't decide whether to take statistics or calculus next term."),("M","If I were you, I'd take the one that fits your major.")), "What does the man suggest?",
  ["Taking both courses", "Choosing the course related to her major", "Asking the professor", "Waiting until next year"], 1, "suggestion", "'If I were you, I'd...' gives advice: take the course that fits her major."),
 (L(("M","Have you seen my umbrella anywhere?"),("W","Isn't that it by the door?")), "What does the woman imply?",
  ["She borrowed the umbrella", "The umbrella may be by the door", "It is not raining", "She has not seen the man today"], 1, "negative question", "A negative question like 'Isn't that it...?' suggests she thinks it is there."),
 (L(("W","The cafeteria raised its prices again."),("M","So I noticed. My lunch cost two dollars more today.")), "What does the man mean?",
  ["He did not notice the change", "He also saw that prices went up", "He no longer eats at the cafeteria", "His lunch was cheaper today"], 1, "agreement", "'So I noticed' confirms he saw the price increase too."),
 (L(("M","I'm going to the bookstore. Do you need anything?"),("W","Now that you mention it, I could use a couple of pens.")), "What does the woman mean?",
  ["She does not need anything", "She would like the man to buy pens", "She will go to the bookstore later", "She already has many pens"], 1, "idiom", "'I could use...' means she would like to have some pens."),
 (L(("W","Did Mark ever return the money you lent him?"),("M","Not yet, but he promised to pay me back on Friday.")), "What does the man mean?",
  ["Mark has already paid him", "Mark will pay him later", "He forgot about the money", "He lent Mark money on Friday"], 1, "detail", "'Not yet' plus the promise for Friday means it will be paid later."),
 (L(("M","Should we take a taxi to the airport?"),("W","With all this traffic, the subway would be quicker.")), "What does the woman suggest?",
  ["Taking the subway", "Waiting for the traffic to clear", "Driving their own car", "Leaving later"], 0, "suggestion", "She says the subway would be faster, so she suggests it."),
 (L(("W","How did your interview go?"),("M","I think I talked too much and listened too little.")), "What does the man imply?",
  ["The interview went very well", "He is not satisfied with how he did", "He missed the interview", "The interviewer talked too much"], 1, "implied meaning", "He criticizes his own performance, so he is not satisfied."),
 (L(("M","I didn't know you could play the piano."),("W","I haven't touched one since high school.")), "What does the woman mean?",
  ["She played the piano long ago", "She plays the piano every day", "She never learned the piano", "She teaches piano in a high school"], 0, "implied meaning", "She has not played since high school, so she played in the past."),
 (L(("W","This apartment is nice, but the rent is a bit high."),("M","Still, it's only a five-minute walk to campus.")), "What does the man imply?",
  ["The rent is too high to accept", "The location makes up for the cost", "They should look for a cheaper place", "The campus is far away"], 1, "contrast", "'Still' introduces an advantage that compensates for the price."),
 (L(("M","Are you going to the department picnic on Saturday?"),("W","I wouldn't miss it for the world.")), "What does the woman mean?",
  ["She will definitely go", "She cannot go", "She has not been invited", "She will go if the weather is good"], 0, "idiom", "'I wouldn't miss it for the world' means she will certainly attend."),
 (L(("W","Did you remember to lock the lab before leaving?"),("M","Oh no, I knew I was forgetting something.")), "What will the man probably do?",
  ["Go back and lock the lab", "Ask the woman to lock it", "Buy a new lock", "Stay in the lab"], 0, "future action", "He realizes he forgot, so he will probably return to lock it."),
 (L(("M","Jenny got the highest grade in the class on the history test."),("W","That doesn't surprise me. She studies every single day.")), "What does the woman mean?",
  ["She expected Jenny to do well", "She is surprised by Jenny's grade", "She also got a high grade", "Jenny rarely studies"], 0, "implied meaning", "'That doesn't surprise me' means she expected it because Jenny studies daily."),
 (L(("W","I'm thinking of joining the swim team."),("M","You'd better get used to early mornings, then. Practice starts at six.")), "What does the man imply about the swim team?",
  ["It practices very early", "It is hard to join", "It needs more members", "It practices in the evening"], 0, "inference", "Practice starts at six in the morning, so she must get up early."),
]
S = []
for i, (lines, prompt, opts, ans, skill, ex) in enumerate(A, 13):
    sid = f"ls-a{i:03d}"
    S.append({"id": sid, "kind": "script", "section": "listening", "part": "A", "lines": lines, "questions": [q(sid + "-q1", prompt, opts, ans, skill, ex)]})

S.append({"id": "ls-c003", "kind": "script", "section": "listening", "part": "C", "title": "How coral reefs grow",
 "lines": L(("N","Listen to part of a lecture in a marine science class."),
  ("P","Most people think of coral as a kind of rock or perhaps a plant, but corals are actually animals. Each coral is made up of thousands of tiny individuals called polyps. A polyp is soft, about the size of a pencil eraser, and it builds a hard cup of calcium carbonate around itself for protection."),
  ("P","When a polyp dies, its hard cup remains, and new polyps grow on top of it. Over hundreds and thousands of years, these layers build up into the huge structures we call reefs. The Great Barrier Reef in Australia, for example, is so large that it can be seen from space."),
  ("P","Now, here's something important. Inside the polyps live tiny algae. The algae use sunlight to make food, and they share that food with the coral. In return, the coral gives the algae a safe place to live. That's why most reef-building corals grow only in shallow, clear water, where sunlight can reach them."),
  ("P","When the water becomes too warm, the coral expels the algae. Without them, the coral loses its color and turns white. We call this bleaching. If the water cools down quickly, the algae can return, but if the high temperatures last too long, the coral may die.")),
 "questions": [
  q("ls-c003-q1","What is the lecture mainly about?",["How coral reefs form and survive","The history of the Great Barrier Reef","Different kinds of ocean algae","How to protect beaches from waves"],0,"main idea","The professor explains what corals are, how reefs grow and what threatens them."),
  q("ls-c003-q2","According to the professor, what is a polyp?",["A type of algae","A tiny coral animal","A piece of rock","A kind of fish"],1,"detail","'Each coral is made up of thousands of tiny individuals called polyps.'"),
  q("ls-c003-q3","Why do most reef-building corals grow in shallow water?",["The water there is warmer","Their algae need sunlight","There are fewer predators","The waves bring them food"],1,"detail","The algae use sunlight to make food, so the corals need clear, shallow water."),
  q("ls-c003-q4","What happens during coral bleaching?",["The coral grows faster","The coral expels its algae and turns white","New polyps grow on old cups","The water becomes clearer"],1,"detail","When water is too warm, coral expels the algae, loses its color and turns white.")]})

for s in S:
    for x in s["questions"]:
        shuffle_q(x, x["id"])
json.dump(S, open(os.path.join(ROOT, "data", "bank", "listening-batch1.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), sum(len(s["questions"]) for s in S))
