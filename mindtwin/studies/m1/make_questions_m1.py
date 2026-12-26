"""Writes questions_m1.json: the held-out questions for round M1. clue -> hidden step (bridge) -> answer.

None of these bridges is a bridge in ../../questions.json, so the gpt-oss study's held-back questions stay untouched.
Elements and animals use the same templates as the practice set; languages and Spanish numbers are new relation types.
A Greek-to-Roman gods group was drafted first and replaced before any measurement: only 4 of its 12 bridges are single
tokens for Qwen2.5-3B, so the decoy rule (at least 5 per group) would have dropped it.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
LAN = """Lisbon|Portugal|Portuguese;Stockholm|Sweden|Swedish;Helsinki|Finland|Finnish;Amsterdam|Netherlands|Dutch;Tehran|Iran|Persian;Kyiv|Ukraine|Ukrainian;Sofia|Bulgaria|Bulgarian;Belgrade|Serbia|Serbian;Zagreb|Croatia|Croatian;Bratislava|Slovakia|Slovak;Riga|Latvia|Latvian;Vilnius|Lithuania|Lithuanian;Tallinn|Estonia|Estonian;Tirana|Albania|Albanian;Tbilisi|Georgia|Georgian;Yerevan|Armenia|Armenian;Ulaanbaatar|Mongolia|Mongolian;Reykjavik|Iceland|Icelandic;Islamabad|Pakistan|Urdu;Dhaka|Bangladesh|Bengali"""
NUM = """legs a spider has|eight|ocho;days in a week|seven|siete;fingers on a human hand|five|cinco;sides of a triangle|three|tres;wheels on a bicycle|two|dos;legs on a dog|four|cuatro;legs on an insect|six|seis;months in a year|twelve|doce;years in a decade|ten|diez;lives a cat is said to have|nine|nueve;noses on a human face|one|uno;players a soccer team has on the field|eleven|once"""
ELE = """is the lightest of all elements|hydrogen|H;humans need to breathe to stay alive|oxygen|O;glows red-orange in bright advertising signs|neon|Ne;is used to make computer chips|silicon|Si;is added to swimming pools to kill germs|chlorine|Cl;is used to make soda cans and kitchen foil|aluminium|Al;is the metal used for second-place Olympic medals|silver|Ag;is used to coat steel so that it does not rust|zinc|Zn;is the fuel of most nuclear power plants|uranium|U;was mixed with copper to make bronze|tin|Sn;is found in bananas and keeps the heart beating steadily|potassium|K;was called brimstone in the Bible|sulfur|S;is used in rechargeable phone batteries|lithium|Li;is added to toothpaste to protect teeth|fluorine|F;burns with a dazzling white flame in fireworks|magnesium|Mg;is the precious metal in car catalytic converters|platinum|Pt;gave its name to the US five-cent coin|nickel|Ni;is the most common noble gas in the air|argon|Ar"""
ANI = """gives milk for feta cheese and climbs rocks|goat|kid;has antlers and lives in the forest|deer|fawn;is a large white bird that glides on lakes|swan|cygnet;is a farm bird that lays eggs|hen|chick;has colourful wings and drinks nectar from flowers|butterfly|caterpillar;is the bird of prey on the seal of the United States|eagle|eaglet;sleeps through the winter in a den and eats honey|bear|cub;has a trunk and large ears|elephant|calf"""
art = lambda w: ('an ' if w[0].lower() in 'aeiou' else 'a ') + w
G = {'languages': (LAN, lambda c: f'What language is mainly spoken in the country whose capital is {c}?', lambda b: f'What language is mainly spoken in {b}?'),
     'numbers': (NUM, lambda c: f'What is the Spanish word for the number of {c}?', lambda b: f'What is the Spanish word for {b}?'),
     'elements': (ELE, lambda c: f'What is the chemical symbol of the element that {c}?', lambda b: f'What is the chemical symbol of {b}?'),
     'animals': (ANI, lambda c: f'What is the word for the young of the animal that {c}?', lambda b: f'What is the word for the young of {art(b)}?')}


def main():
    old = {q['bridge'].lower() for q in json.load(open(os.path.join(HERE, '..', '..', 'questions.json')))}
    out = []
    for g, (rows, two, one) in G.items():
        for i, r in enumerate(rows.split(';')):
            c, b, a = r.strip().split('|')
            out.append({'id': f'm1-{g}-{i:02d}', 'group': g, 'split': 'heldout_m1', 'bridge': b, 'answer': a,
                        'two_hop': two(c), 'one_hop': one(b), 'copy': f'Repeat this word: {a}'})
    for g in G:
        x = [q for q in out if q['group'] == g]
        assert len(x) >= 8 and len({q['bridge'].lower() for q in x}) == len(x) == len({q['answer'].lower() for q in x}), g
    for q in out:
        words = q['two_hop'].lower().replace('?', '').split()
        assert q['bridge'].lower() not in q['two_hop'].lower() and q['answer'].lower() not in words, q
        assert q['answer'].lower() not in q['one_hop'].lower().replace('?', '').split(), q
        assert q['bridge'].lower() not in old, f"{q['bridge']} is a bridge in questions.json"
    json.dump(out, open(os.path.join(HERE, 'questions_m1.json'), 'w'), indent=1)
    print({g: sum(q['group'] == g for q in out) for g in G}, len(out))


if __name__ == '__main__':
    main()
