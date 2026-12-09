import json
C = [
 ("___ the first transcontinental railroad was completed in 1869, crossing the United States took months.", ["Before", "It was before", "Before that", "That before"], 0, "adverb clause connector", "An adverb clause needs a subordinating conjunction ('Before') followed by subject + verb."),
 ("The giant sequoia, ___ in the Sierra Nevada, is among the largest living organisms.", ["which found", "found mainly", "it is found", "is found mainly"], 1, "reduced relative clause", "'found mainly in...' is a reduced form of 'which is found mainly in...'. The sentence already has its main verb ('is')."),
 ("Not until the invention of the telescope ___ the moons of Jupiter.", ["astronomers could see", "could astronomers see", "astronomers seeing", "did see astronomers"], 1, "inversion", "A sentence that starts with 'Not until...' requires question word order: auxiliary + subject + verb."),
 ("___ is the process by which plants convert sunlight into chemical energy.", ["Photosynthesis", "That photosynthesis", "Photosynthesis, which", "It photosynthesis"], 0, "missing subject", "The sentence needs a simple noun subject for 'is'."),
 ("The more carefully a scientist designs an experiment, ___ the results are likely to be.", ["reliable", "the more reliable", "more reliable", "most reliable"], 1, "double comparative", "The pattern is 'the more X, the more Y'; both halves need 'the' + comparative."),
 ("Coral reefs provide shelter for thousands of species, ___ them some of the most diverse ecosystems on Earth.", ["make", "which make", "making", "to have made"], 2, "participial phrase", "After a complete clause and a comma, a present participle ('making') adds a result of the whole idea."),
 ("Benjamin Franklin was not only a printer ___ a diplomat and a scientist.", ["and also", "but also", "as well", "or else"], 1, "paired conjunction", "'not only' is always paired with 'but also'."),
 ("Glaciers move so slowly ___ their motion is rarely visible to the eye.", ["that", "than", "as", "which"], 0, "so...that", "'so + adverb/adjective' is completed by 'that' + clause."),
 ("In 1848, gold ___ at Sutter's Mill in California.", ["discovered", "was discovered", "has discovered", "discovering"], 1, "passive voice", "Gold did not discover anything; it was discovered. The past passive is 'was discovered'."),
 ("Scientists still debate ___ the dinosaurs disappeared so suddenly.", ["why", "because", "the reason", "for"], 0, "noun clause", "'debate' needs an object; 'why + subject + verb' forms a noun clause."),
 ("Mercury is the planet ___ to the Sun.", ["closer", "most close", "closest", "the closest of"], 2, "superlative", "Among all planets, use the superlative 'closest'. 'the' is already before 'planet'."),
 ("Although ___ for her novels, Willa Cather also wrote poetry.", ["best knowing", "she best known", "best known", "was best known"], 2, "reduced adverb clause", "'Although best known' is a reduced form of 'Although she is best known'."),
 ("The Rocky Mountains extend ___ northern Canada to New Mexico.", ["from", "between", "since", "out"], 0, "preposition", "The pair is 'from X to Y'. 'between' would need 'and'."),
 ("It was the printing press ___ made books affordable for ordinary people.", ["and", "that", "what", "it"], 1, "cleft sentence", "The cleft pattern is 'It was X that...'."),
 ("Had the levees been stronger, the city ___ less damage.", ["would suffer", "will have suffered", "would have suffered", "had suffered"], 2, "conditional", "'Had the levees been' = 'If the levees had been' (past unreal), so the result is 'would have + past participle'."),
]
E = [
 (["The ", "chemical", " element helium ", "were", " first detected ", "in", " the spectrum of the Sun ", "before", " it was found on Earth."], 1, "subject-verb agreement", "The subject 'helium' is singular: 'was first detected'."),
 (["Many ", "species", " of birds migrate ", "thousand", " of kilometers ", "each", " year to ", "reach", " warmer climates."], 1, "noun form", "'thousands of kilometers' needs the plural."),
 (["The Great Lakes ", "contain", " about twenty percent of the world's fresh surface water, and ", "its", " shores are home to ", "more than", " thirty million ", "people", "."], 1, "pronoun agreement", "The possessive refers to 'the Great Lakes' (plural): 'their shores'."),
 (["Thomas Edison is ", "remembered", " for inventing the phonograph, improving the light bulb, and ", "he developed", " a ", "practical", " system of electric ", "power", "."], 1, "parallel structure", "The list uses -ing forms: inventing, improving, developing."),
 (["", "Despite of", " its small size, the hummingbird ", "can", " fly ", "remarkably", " long distances ", "during", " migration."], 0, "preposition", "Use 'Despite' or 'In spite of', never 'Despite of'."),
 (["Jazz, ", "which", " developed in New Orleans ", "in", " the early twentieth century, ", "combine", " African and European musical ", "traditions", "."], 2, "subject-verb agreement", "The subject is 'Jazz' (singular): 'combines'. The relative clause between commas does not change it."),
 (["The Amazon rainforest ", "produces", " a large ", "portion", " of the oxygen ", "that", " many species ", "depends on", "."], 3, "subject-verb agreement", "'many species' is plural: 'depend on'."),
 (["", "Economy", " growth in the nineteenth century was ", "largely", " driven by ", "the", " expansion of the ", "railroads", "."], 0, "word form", "Before a noun we need the adjective: 'Economic growth'."),
 (["Marie Curie was ", "the first", " person to ", "win", " Nobel Prizes in two ", "difference", " scientific ", "fields", "."], 2, "word form", "An adjective is needed before 'scientific fields': 'different'."),
 (["Bats use echolocation ", "to", " find insects ", "in", " complete darkness, ", "an", " ability that ", "scientists have studied it", " for decades."], 3, "redundant pronoun", "'that' already is the object of 'studied'; 'it' repeats it."),
 (["The ", "amount", " of people living in cities has ", "increased", " dramatically ", "since", " the ", "Industrial", " Revolution."], 0, "countable vs uncountable", "'people' is countable: 'the number of people'."),
 (["Elephants are ", "able", " to communicate ", "each other", " using low-frequency sounds ", "that", " humans ", "cannot", " hear."], 1, "preposition", "'communicate with each other'."),
 (["The novel was ", "such", " popular that it ", "was", " translated into ", "more than", " forty languages ", "within", " a decade."], 0, "so vs such", "Before an adjective alone use 'so': 'so popular that'. 'such' goes before a noun phrase ('such a popular book')."),
 (["Before the invention of refrigeration, people ", "preserved", " food by ", "drying", ", salting, ", "or to smoke", " ", "it", "."], 2, "parallel structure", "The list after 'by' uses -ing forms: drying, salting, or smoking it."),
 (["Each of the planets in our solar system ", "follows", " an elliptical ", "orbit", " around ", "the", " Sun at ", "their", " own speed."], 3, "pronoun agreement", "'Each' is singular: 'its own speed'."),
 (["The Wright brothers' first flight ", "lasted", " only twelve seconds, ", "yet", " it ", "changing", " transportation ", "forever", "."], 2, "verb form", "The clause after 'yet' needs a finite verb: 'it changed'."),
 (["Ice is ", "less", " dense ", "as", " liquid water, which is why ", "it", " floats ", "on", " lakes in winter."], 1, "comparison", "A comparative ('less dense') is followed by 'than'."),
 (["The museum's collection includes ", "many", " fossils, ", "several", " rare minerals, ", "and", " ", "a lot artifacts", " from ancient Greece."], 3, "quantifier", "'a lot of artifacts' needs 'of'."),
 (["The ", "discover", " of penicillin in 1928 ", "transformed", " the ", "treatment", " of bacterial ", "infections", "."], 0, "word form", "After 'The' and before 'of' a noun is needed: 'discovery'."),
 (["Abraham Lincoln, ", "who", " ", "were", " born in a log cabin in Kentucky, ", "became", " the sixteenth president of ", "the", " United States."], 1, "subject-verb agreement", "'who' refers to Lincoln (singular): 'was born'."),
 (["Tornadoes ", "are", " most common in the central United States, ", "where", " warm moist air ", "meet", " cold dry air ", "from", " Canada."], 2, "subject-verb agreement", "'warm moist air' is uncountable and singular: 'meets'."),
 (["The human brain ", "contains", " ", "billions", " of nerve cells that ", "communicate", " through ", "electrical and chemistry", " signals."], 3, "parallel structure", "Two adjectives joined by 'and': 'electrical and chemical signals'."),
 (["The Pacific Ocean is ", "more large", " than ", "all", " of Earth's land ", "areas", " ", "combined", "."], 0, "comparative form", "One-syllable adjectives take -er: 'larger'."),
 (["Students ", "who", " ", "sleeps", " well before an exam ", "generally", " perform ", "better", " than those who do not."], 1, "subject-verb agreement", "'who' refers to 'Students' (plural): 'who sleep'."),
 (["The first public library in America ", "was", " founded ", "by", " Benjamin Franklin and ", "a group of", " friends ", "on", " 1731."], 3, "preposition", "Years take 'in': 'in 1731'. 'on' is for days and dates."),
]
out = []
for i, (stem, opts, ans, skill, ex) in enumerate(C, 1):
    out.append({"id": f"st-c{i:03d}", "kind": "item", "section": "structure", "type": "completion", "stem": stem, "options": opts, "answer": ans, "skill": skill, "explanation": ex})
for i, (parts, ans, skill, ex) in enumerate(E, 1):
    assert len(parts) == 9
    out.append({"id": f"st-e{i:03d}", "kind": "item", "section": "structure", "type": "error", "parts": parts, "options": [parts[1], parts[3], parts[5], parts[7]], "answer": ans, "skill": skill, "explanation": ex})
from shuffle import shuffle_q
for x in out:
    if x["type"] == "completion":
        shuffle_q(x, x["id"])
json.dump(out, open("/mnt/project-files/toplexio/data/bank/structure-starter.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), Counter(x["answer"] for x in out))
