import json
from shuffle import shuffle_q
S = []
def L(*pairs):
    return [{"speaker": s, "text": t} for s, t in pairs]
def q(qid, prompt, options, answer, skill, explanation):
    return {"id": qid, "prompt": prompt, "options": options, "answer": answer, "skill": skill, "explanation": explanation}

A = [
 (L(("W", "Are you going to the library tonight to work on the chemistry report?"), ("M", "I'd love to, but I promised my roommate I'd help him move.")),
  "What does the man mean?", ["He will help his roommate instead", "He already finished the report", "He will meet the woman at the library", "His roommate will help with the report"], 0, "implied refusal", "'I'd love to, but...' politely says no; he has another commitment."),
 (L(("M", "I can't believe how crowded the cafeteria is today."), ("W", "Tell me about it. I waited twenty minutes just to get a sandwich.")),
  "What does the woman mean?", ["She wants to hear more about the cafeteria", "She agrees that it is very crowded", "She did not buy anything", "She prefers to eat somewhere else"], 1, "idiom", "'Tell me about it' is an idiom that means 'I agree completely'."),
 (L(("W", "Professor Lee said the deadline for the paper has been moved."), ("M", "Moved up or pushed back?")),
  "What does the man want to know?", ["Who changed the deadline", "Whether the deadline is earlier or later", "Where to submit the paper", "How long the paper should be"], 1, "idiom", "'moved up' = earlier; 'pushed back' = later. He asks which one."),
 (L(("M", "Do you know if the bookstore still has copies of the economics textbook?"), ("W", "They had sold out when I went this morning, but they're expecting more on Friday.")),
  "What does the woman imply?", ["The man should buy the book online", "The man can get the book later in the week", "The book is not required", "She will lend the man her book"], 1, "inference", "New copies arrive on Friday, so he can get one then."),
 (L(("W", "This printer is jammed again. I need these copies for my presentation."), ("M", "Why don't you try the one in the computer lab downstairs?")),
  "What does the man suggest?", ["Fixing the printer", "Giving the presentation without copies", "Using another printer", "Asking the lab for help"], 2, "suggestion", "'Why don't you...' introduces a suggestion: use the printer downstairs."),
 (L(("M", "Did you understand the instructions for the lab assignment?"), ("W", "Not entirely. I'm going to ask the teaching assistant after class.")),
  "What will the woman probably do?", ["Skip the assignment", "Ask the teaching assistant for help", "Read the instructions again at home", "Work with the man"], 1, "future action", "She says she will ask the teaching assistant."),
 (L(("W", "I heard you got an internship at the museum this summer."), ("M", "I wish. They chose someone with more experience.")),
  "What does the man mean?", ["He did not get the internship", "He is going to work at the museum", "He has a lot of experience", "He prefers a different internship"], 0, "implied meaning", "'I wish' means it is not true: he wanted it but did not get it."),
 (L(("M", "Should I bring anything to the study group tonight?"), ("W", "Just your notes from last week. Snacks are on me.")),
  "What does the woman mean?", ["The man should bring snacks", "She will bring the food", "The study group is canceled", "She forgot her notes"], 1, "idiom", "'X is on me' means 'I will pay for or provide X'."),
 (L(("W", "Your essay was excellent. Did it take you long?"), ("M", "I'll say. I rewrote the introduction at least five times.")),
  "What does the man mean?", ["The essay took a long time", "He wants to say something else", "He wrote it quickly", "He did not write the introduction"], 0, "idiom", "'I'll say' expresses strong agreement: yes, it took a long time."),
 (L(("M", "The bus to the stadium leaves in five minutes."), ("W", "Then we'd better get going, or we'll have to walk.")),
  "What does the woman suggest?", ["They should walk to the stadium", "They should leave right away", "The bus is late", "They should take a taxi"], 1, "suggestion", "'We'd better get going' means they should leave now to catch the bus."),
 (L(("W", "Have you finished reading the novel for literature class?"), ("M", "I could hardly put it down.")),
  "What does the man mean?", ["He found the novel very interesting", "He did not like the novel", "He could not find the novel", "He has not started the novel"], 0, "idiom", "'I could hardly put it down' means the book was so interesting that he kept reading."),
 (L(("M", "I'm thinking of taking five courses next semester."), ("W", "Are you sure? Last time you said four was too many.")),
  "What does the woman imply?", ["Five courses may be too many for the man", "She is also taking five courses", "The man should take more courses", "Four courses were easy for the man"], 0, "inference", "She reminds him that four was already too many, so five may be a problem."),
]
for i, (lines, prompt, opts, ans, skill, ex) in enumerate(A, 1):
    S.append({"id": f"ls-a{i:03d}", "kind": "script", "section": "listening", "part": "A", "lines": lines,
              "questions": [q(f"ls-a{i:03d}-q1", prompt, opts, ans, skill, ex)]})

S.append({"id": "ls-b001", "kind": "script", "section": "listening", "part": "B", "title": "Changing a major",
 "lines": L(("N", "Listen to a conversation between two students."),
  ("M", "Hi, Sarah. You look worried. Is everything okay?"),
  ("W", "Oh, hi, David. I just came from the advising office. I'm thinking about changing my major from biology to environmental science."),
  ("M", "Really? But you've always said you wanted to go to medical school."),
  ("W", "I know, but last semester I volunteered with a group that tests water quality in local rivers, and I loved it. I realized I'm more interested in ecosystems than in hospitals."),
  ("M", "That makes sense. Will you have to start over?"),
  ("W", "Not completely. Most of my biology and chemistry courses count toward the new major. The adviser said I'd only need one extra semester, mostly because of a required field course in geology."),
  ("M", "One semester isn't bad. What's worrying you, then?"),
  ("W", "My parents. They've been telling everyone I'm going to be a doctor. I'm not sure how they'll react."),
  ("M", "Maybe you could show them what environmental scientists actually do. My cousin works for the state water agency. I could ask her if you could visit her office."),
  ("W", "That would be great. If they see it's a real career, they might feel better about it.")),
 "questions": [
  q("ls-b001-q1", "What are the speakers mainly discussing?", ["The woman's plan to change her major", "The man's cousin's job", "A biology exam", "How to get into medical school"], 0, "main idea", "The conversation centers on Sarah changing from biology to environmental science."),
  q("ls-b001-q2", "Why did the woman become interested in environmental science?", ["Her parents suggested it", "She volunteered testing river water", "Her adviser recommended it", "She failed a biology course"], 1, "detail", "She volunteered with a group that tests water quality and loved it."),
  q("ls-b001-q3", "Why will the woman need an extra semester?", ["She has to repeat chemistry", "She must take a geology field course", "She plans to study abroad", "She wants to work part time"], 1, "detail", "The extra semester is 'mostly because of a required field course in geology'."),
  q("ls-b001-q4", "What does the man offer to do?", ["Talk to the woman's parents", "Help her with geology", "Ask his cousin about an office visit", "Go with her to the adviser"], 2, "detail", "He offers to ask his cousin at the state water agency about a visit.")]})

S.append({"id": "ls-b002", "kind": "script", "section": "listening", "part": "B", "title": "Group project problem",
 "lines": L(("N", "Listen to a conversation between a student and a professor."),
  ("W", "Professor Grant, do you have a minute? It's about the group project for marketing."),
  ("M", "Of course, Emily. Come in. What's going on?"),
  ("W", "Well, there are four people in my group, but one of them hasn't come to any of our meetings, and he hasn't answered our messages for two weeks."),
  ("M", "I see. Has he done any part of the work?"),
  ("W", "Nothing so far. The rest of us have divided his section, but we're worried it'll affect our grade."),
  ("M", "I appreciate you telling me. Grades for this project aren't only for the group. Each of you will also submit a short report on what you personally contributed, and that counts for half of your grade."),
  ("W", "Oh, I didn't realize that. That's a relief."),
  ("M", "I'll also contact him myself. Sometimes students are dealing with problems we don't know about. In the meantime, keep notes of your meetings and who did each task."),
  ("W", "We've been doing that already. I'll send you a copy."),
  ("M", "Perfect. That will help me be fair to everyone.")),
 "questions": [
  q("ls-b002-q1", "Why does the student go to see the professor?", ["To ask for a deadline extension", "To report a problem with a group member", "To change to another group", "To discuss her grade on an exam"], 1, "main idea", "One member has not attended meetings or done any work."),
  q("ls-b002-q2", "What is the student worried about?", ["Her group's grade", "Her absence from class", "Losing her notes", "The professor's opinion of her"], 0, "detail", "She is worried it will affect their grade."),
  q("ls-b002-q3", "What information does the professor give that reassures the student?", ["The project is optional", "Half of each grade is based on an individual report", "The group can have only three members", "The deadline has been changed"], 1, "detail", "Each student submits a report on their own contribution, worth half the grade."),
  q("ls-b002-q4", "What will the student probably do next?", ["Send the professor a copy of the meeting notes", "Call the missing student", "Rewrite the whole project", "Drop the course"], 0, "future action", "She says she will send him a copy of their notes.")]})

S.append({"id": "ls-c001", "kind": "script", "section": "listening", "part": "C", "title": "Honeybee communication",
 "lines": L(("N", "Listen to part of a talk in a biology class."),
  ("P", "Today I want to look at one of the most remarkable communication systems in the animal world: the dance of the honeybee. When a forager bee finds a good source of nectar, she returns to the hive and performs a series of movements on the surface of the honeycomb. Other bees gather around her, follow her movements, and then fly out to find the food themselves."),
  ("P", "There are two main types of dance. If the food is close, within about fifty meters of the hive, the bee performs what is called a round dance. She simply runs in small circles, first one way and then the other. This tells the other bees that food is nearby, but not exactly where."),
  ("P", "For food that is farther away, the bee performs the waggle dance. She runs in a straight line while shaking her body from side to side, then circles back and repeats the run. The angle of that straight run tells the direction of the food. If she runs straight up the honeycomb, the food is in the direction of the sun. If she runs at an angle to the right of vertical, the food is at that same angle to the right of the sun. And the length of the waggle run tells the distance: the longer the run, the farther the food."),
  ("P", "What's amazing is that the sun moves across the sky during the day, and bees adjust their dances to account for that movement. This system was first explained by the Austrian scientist Karl von Frisch, who received a Nobel Prize for his work in 1973.")),
 "questions": [
  q("ls-c001-q1", "What is the talk mainly about?", ["How bees produce honey", "How honeybees tell others where food is", "The life of Karl von Frisch", "Why bees are attracted to the sun"], 1, "main idea", "The professor describes the dances that communicate the location of food."),
  q("ls-c001-q2", "What does a round dance indicate?", ["The food is far from the hive", "The food is close to the hive", "There is danger near the hive", "The hive needs to move"], 1, "detail", "A round dance is used for food within about fifty meters."),
  q("ls-c001-q3", "What does the angle of the waggle run show?", ["The amount of food", "The direction of the food relative to the sun", "The time of day", "The type of flower"], 1, "detail", "The angle of the straight run tells the direction of the food relative to the sun."),
  q("ls-c001-q4", "According to the speaker, what does a longer waggle run mean?", ["The food is farther away", "The food is sweeter", "More bees are needed", "The sun is low in the sky"], 0, "detail", "'The longer the run, the farther the food.'"),
  q("ls-c001-q5", "What does the professor find amazing?", ["That bees can see colors", "That bees adjust their dances as the sun moves", "That bees dance only in the morning", "That a scientist won a prize for studying bees"], 1, "detail", "'bees adjust their dances to account for that movement'.")]})

S.append({"id": "ls-c002", "kind": "script", "section": "listening", "part": "C", "title": "The first public libraries",
 "lines": L(("N", "Listen to a talk given by a guide at a city library."),
  ("W", "Welcome, everyone, to the Central Library. Before we begin the tour, I'd like to tell you a little about how public libraries started in this country."),
  ("W", "In the eighteenth century, books were expensive, and most people could not afford to buy many of them. One solution was the subscription library. Members paid a fee to join, and the money was used to buy books that all members could borrow. One of the earliest was founded in Philadelphia in 1731 by a group of young tradesmen who wanted to improve their education."),
  ("W", "However, subscription libraries were still not open to everyone. The idea of a library supported by taxes and free to all residents developed later. In the 1850s, the city of Boston opened one of the first large free public libraries, and other cities soon followed."),
  ("W", "The greatest expansion came at the end of the nineteenth century, when a wealthy businessman, Andrew Carnegie, offered money to build library buildings. There was one condition: each town had to provide the land and promise to pay for books, staff, and maintenance every year. More than sixteen hundred libraries were built in this country with his support, and many of them, including this one, are still in use."),
  ("W", "Now, if you'll follow me, we'll start in the reading room, which still has its original windows from 1904.")),
 "questions": [
  q("ls-c002-q1", "What is the main purpose of the talk?", ["To explain library rules", "To give a short history of public libraries", "To describe the life of Andrew Carnegie", "To ask visitors for donations"], 1, "main idea", "The guide summarizes how public libraries developed before the tour."),
  q("ls-c002-q2", "How did subscription libraries get money for books?", ["From taxes", "From member fees", "From a wealthy businessman", "From selling old books"], 1, "detail", "Members paid a fee that was used to buy books."),
  q("ls-c002-q3", "What was new about the Boston library in the 1850s?", ["It was supported by taxes and free to all residents", "It was the first library in the country", "It was built by Andrew Carnegie", "It only lent books to tradesmen"], 0, "detail", "It was one of the first large free public libraries supported by taxes."),
  q("ls-c002-q4", "What did towns have to do to receive Carnegie's money?", ["Name the library after him", "Provide land and pay yearly costs", "Charge a membership fee", "Build the library within one year"], 1, "detail", "They had to provide the land and pay for books, staff and maintenance every year."),
  q("ls-c002-q5", "What can be inferred about the Central Library?", ["It was built with Carnegie's support", "It is a subscription library", "It was founded in 1731", "It will close soon"], 0, "inference", "'many of them, including this one, are still in use' and its windows date from 1904.")]})

for s in S:
    for x in s["questions"]:
        shuffle_q(x, x["id"])
json.dump(S, open("/mnt/project-files/toplexio/data/bank/listening-starter.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(S), sum(len(s["questions"]) for s in S), Counter(x["answer"] for s in S for x in s["questions"]))
