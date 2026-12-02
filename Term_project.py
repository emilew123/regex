import os
import json
import graphviz

os.environ["PATH"] += os.pathsep + '/opt/homebrew/bin' + os.pathsep + '/usr/local/bin' + os.pathsep + '/usr/bin'


en_uzak_index = -1
beklenen_kurallar = set()

def grameri_yukle(dosya_yolu):
    gramer = {}
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as f:
            for satir in f:
                satir = satir.strip()
                if not satir or "::=" not in satir: continue
                sol, sag = satir.split("::=")
                sol = sol.strip()
                # for Greedy matching 
                secenekler = [s.strip().split() for s in sag.split("|")]
                secenekler.sort(key=len, reverse=True)
                gramer[sol] = secenekler
        return gramer
    except:
        return None

def parse_et(kural_adi, kelimeler, index, gramer):
    global en_uzak_index, beklenen_kurallar
    
    # Error Following
    if index > en_uzak_index:
        en_uzak_index = index
        beklenen_kurallar = {kural_adi}
    elif index == en_uzak_index:
        beklenen_kurallar.add(kural_adi)

    # 1. Terminal (Leaf) Control
    if kural_adi not in gramer:
        if index < len(kelimeler) and kelimeler[index] == kural_adi:
            return True, index + 1, {"name": kural_adi, "children": []}
        return False, index, None

    # 2. Non-Terminal (Branch) Control
    for alternatif in gramer[kural_adi]:
        gecici_index = index
        hata_var = False
        alt_dallar = []
        
        for parca in alternatif:
            if parca in ["ε", "epsilon"]:
                alt_dallar.append({"name": "ε", "children": []})
                continue
            
            basarili, yeni_index, dugum = parse_et(parca, kelimeler, gecici_index, gramer)
            if basarili:
                gecici_index = yeni_index
                alt_dallar.append(dugum)
            else:
                hata_var = True
                break
        
        if not hata_var:
            return True, gecici_index, {"name": kural_adi, "children": alt_dallar}
            
    return False, index, None

def agaci_ciz(dugum, dot=None):
    if dot is None:
        dot = graphviz.Digraph(format='jpeg')
    d_id = str(id(dugum))
    dot.node(d_id, dugum['name'])
    for cocuk in dugum['children']:
        c_id = agaci_ciz(cocuk, dot)
        dot.edge(d_id, c_id)
    return d_id

def beklenen_terminalleri_listele(kurallar, gramer):
    liste = []
    for k in kurallar:
        if k in gramer:
            for alt in gramer[k]:
                if alt[0] not in gramer:
                    liste.append(f'"{alt[0]}"')
        else:
            liste.append(f'"{k}"')
    return list(set(liste))

def main():
    global en_uzak_index, beklenen_kurallar
    
    g_dosya = input("Gramer dosyası: ")
    gramer = grameri_yukle(g_dosya)
    if not gramer: return
    
    s_dosya = input("Cümleler dosyası: ")
    baslangic_kurali = list(gramer.keys())[0]

    with open(s_dosya, "r", encoding="utf-8") as f:
        sayac = 1
        for satir in f:
            satir = satir.strip()
            temiz_satir = satir.replace("ε", "").replace("epsilon", "").strip()
            
            if not temiz_satir:
                tokenlar = []
                input_gorunumu = "ε"
            else:
                input_gorunumu = satir
                tokenlar = temiz_satir.split() if " " in temiz_satir else list(temiz_satir)
            
            en_uzak_index = -1
            beklenen_kurallar = set()
            
            gecerli, son_index, agac_yapisi = parse_et(baslangic_kurali, tokenlar, 0, gramer)

            print(f"\nInput: {input_gorunumu}")
            
            if gecerli and son_index == len(tokenlar):
                print("Valid")
                # JSON
                with open(f"tree_{sayac}.json", "w", encoding="utf-8") as j:
                    json.dump(agac_yapisi, j, indent=4, ensure_ascii=False)
                # JPEG
                dot = graphviz.Digraph(format='jpeg')
                agaci_ciz(agac_yapisi, dot)
                dot.render(f"tree_{sayac}", cleanup=True)
            else:
                print("Invalid")
                print("Error:")
                if en_uzak_index < len(tokenlar):
                    print(f" • Where the error occurs: at token {en_uzak_index} (\"{tokenlar[en_uzak_index]}\")")
                else:
                    print(f" • Where the error occurs: at the end of sentence")
                
                beklenenler = beklenen_terminalleri_listele(beklenen_kurallar, gramer)
                print(f" • What was expected: {', '.join(beklenenler[:3])} to match {list(beklenen_kurallar)[0]}")
                print(f" • Why: The sequence does not satisfy the rules of '{baslangic_kurali}'")
            
            print("-" * 40)
            sayac += 1

if __name__ == "__main__":
    main()