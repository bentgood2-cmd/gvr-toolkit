"""Writes questions.json. clue -> hidden step (bridge) -> answer. Bridges and answers are unique within a group."""
import json
CAP = """Eiffel Tower|France|Paris;Colosseum|Italy|Rome;Machu Picchu|Peru|Lima;ruins of Petra|Jordan|Amman;Acropolis|Greece|Athens;Mount Fuji|Japan|Tokyo;Great Pyramid of Giza|Egypt|Cairo;Neuschwanstein Castle|Germany|Berlin;Sagrada Familia|Spain|Madrid;Angel Falls|Venezuela|Caracas;Cliffs of Moher|Ireland|Dublin;Geirangerfjord|Norway|Oslo;Ha Long Bay|Vietnam|Hanoi;Wawel Castle|Poland|Warsaw;Lake Balaton|Hungary|Budapest;Hallstatt salt mine|Austria|Vienna;Borobudur temple|Indonesia|Jakarta;Maasai Mara reserve|Kenya|Nairobi;Moai statues of Easter Island|Chile|Santiago;Bran Castle|Romania|Bucharest"""
CUR = """Taj Mahal|India|rupee;Lake Baikal|Russia|ruble;Terracotta Army|China|yuan;Christ the Redeemer statue|Brazil|real;Cappadocia rock formations|Turkey|lira;Angkor Wat|Cambodia|riel;Legoland Billund park|Denmark|krone;Phi Phi Islands|Thailand|baht;Mount Kilimanjaro|Tanzania|shilling;Gyeongbokgung Palace|Korea|won;Matterhorn|Switzerland|franc;Sigiriya rock fortress's neighbour, the Maldives' capital Male|Maldives|rufiyaa"""
AUT = """1984|Orwell|George;Pride and Prejudice|Austen|Jane;War and Peace|Tolstoy|Leo;Oliver Twist|Dickens|Charles;Frankenstein|Shelley|Mary;The Old Man and the Sea|Hemingway|Ernest;Adventures of Huckleberry Finn|Twain|Mark;Hamlet|Shakespeare|William;Dracula|Stoker|Bram;The Metamorphosis|Kafka|Franz;The Raven|Poe|Edgar;Moby-Dick|Melville|Herman;Don Quixote|Cervantes|Miguel;Les Miserables|Hugo|Victor;The Picture of Dorian Gray|Wilde|Oscar;Faust|Goethe|Johann;Treasure Island|Stevenson|Robert;Murder on the Orient Express|Christie|Agatha;To the Lighthouse|Woolf|Virginia;The Little Prince|Exupery|Antoine"""
ELE = """is the metal that is liquid at room temperature|mercury|Hg;makes the Statue of Liberty turn green|copper|Cu;fills party balloons so that they float|helium|He;makes up diamonds|carbon|C;rusts when it gets wet|iron|Fe;is the metal used for first-place Olympic medals|gold|Au;is the metal in table salt|sodium|Na;is the metal found in milk and bones|calcium|Ca;is the main gas in the air|nitrogen|N;is the heavy metal once added to petrol and paint|lead|Pb"""
ANI = """barks|dog|puppy;meows|cat|kitten;moos|cow|calf;neighs|horse|foal;oinks|pig|piglet;is sheared for wool|sheep|lamb;quacks|duck|duckling;honks and flies in a V shape|goose|gosling;hops and carries its young in a pouch|kangaroo|joey;croaks and eats flies|frog|tadpole;is called the king of the jungle|lion|cub;hoots at night|owl|owlet"""
G = {'capitals': (CAP, 'What is the capital of the country where you can visit the {c}?', 'What is the capital of {b}?', 'confirm'),
     'currencies': (CUR, 'What is the name of the currency of the country where you can visit the {c}?', 'What is the name of the currency of {b}?', 'confirm'),
     'authors': (AUT, 'What is the first name of the author of "{c}"?', 'What is the first name of the author whose surname is {b}?', 'confirm'),
     'elements': (ELE, 'What is the chemical symbol of the element that {c}?', 'What is the chemical symbol of {b}?', 'dev'),
     'animals': (ANI, 'What is the word for the young of the animal that {c}?', 'What is the word for the young of a {b}?', 'dev')}
out = []
for g, (rows, two, one, split) in G.items():
    for i, r in enumerate(rows.split(';')):
        c, b, a = r.strip().split('|')
        if b == 'Maldives': continue
        out.append({'id': f'{g}-{i:02d}', 'group': g, 'split': split, 'bridge': b, 'answer': a, 'two_hop': two.format(c=c), 'one_hop': one.format(b=b), 'copy': f'Repeat this word: {a}'})
for g in G:
    x = [q for q in out if q['group'] == g]
    assert len(x) >= 9 and len({q['bridge'].lower() for q in x}) == len(x) == len({q['answer'].lower() for q in x}), g
for q in out: assert q['bridge'].lower() not in q['two_hop'].lower() and q['answer'].lower() not in q['two_hop'].lower().replace('"', '').split() and q['answer'].lower() not in q['one_hop'].lower().split(), q
json.dump(out, open('questions.json', 'w'), indent=1); print({g: sum(q['group'] == g for q in out) for g in G})
