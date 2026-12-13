"""Starter fifth-grade multiple-choice math sets, one set per variant."""

def questions(variant):
    n = variant - 1
    rows = [
        (f"Hisoblang: {18+n} + {7+n} × 2", (18+n)+(7+n)*2),
        (f"Hisoblang: ({42+n*2} − {17+n}) × 3", (42+n*2-17-n)*3),
        (f"{72+n*8} ta konfet 8 bolaga teng taqsimlandi. Har biri nechta oladi?", (72+n*8)//8),
        (f"{120+n*4} sonining 25 foizini toping.", (120+n*4)//4),
        (f"Perimetri {48+n*4} sm bo‘lgan kvadratning bir tomoni necha sm?", (48+n*4)//4),
        (f"{95+n} kg olmaning {37+n} kg qismi ishlatildi. Necha kg qoldi?", 95+n-37-n),
        (f"{84+n*2} ta qalamning yarmi necha dona?", (84+n*2)//2),
        (f"{325+n*10} santimetrda nechta to‘liq metr bor?", (325+n*10)//100),
        (f"Ketma-ket uchta sonning yig‘indisi {72+n*3}. O‘rtadagi sonni toping.", (72+n*3)//3),
        (f"{86+n*2} dan {39+n} ni ayiring.", 86+n*2-39-n),
        (f"{40+n*4} ta olmaning {10+n} tasi qizil. Qizil olmalarning ulushini foizda toping.", 25),
        (f"To‘g‘ri to‘rtburchakning bo‘yi {12+n} sm, eni 7 sm. Yuzini toping.", (12+n)*7),
        (f"{147+n*8} sonini 9 ga bo‘lgandagi qoldiqni toping.", (147+n*8)%9),
        (f"{24+n*6} litr sharbat 6 ta idishga teng quyildi. Har birida necha litr?", (24+n*6)//6),
        (f"{4+n} haftada necha kun bor?", (4+n)*7),
        (f"Hisoblang: {100+n} − {47+n} + 18", 71),
        (f"{145+n*5} minut necha to‘liq soat bo‘ladi?", (145+n*5)//60),
        (f"{90+n*3} ning uchdan bir qismini toping.", (90+n*3)//3),
        (f"{18+n} ta stulning har birida 4 tadan oyoq bor. Jami oyoqlar nechta?", (18+n)*4),
        (f"{144+n*6} dan 6 marta kichik sonni toping.", (144+n*6)//6),
        (f"Uchburchak burchaklari {50+n}°, 60° va x°. x ni toping.", 70-n),
        (f"{120+n*12} betli kitobdan har kuni 12 bet o‘qilsa, necha kunda tugaydi?", (120+n*12)//12),
        (f"{67+n*3} dan keyingi 5 ga karrali sonni toping.", ((67+n*3)//5+1)*5),
        (f"Tomoni {8+n} sm bo‘lgan kvadratning perimetrini toping.", (8+n)*4),
        (f"Bir sonning yarmi {36+n}. Shu sonni toping.", (36+n)*2),
    ]
    data=[]
    for i,(text,answer) in enumerate(rows,1):
        choices=list(dict.fromkeys([answer, answer+2, max(0,answer-3), answer+7]))
        while len(choices)<4: choices.append(answer+len(choices)+9)
        # Rotate the correct answer position between questions and variants.
        shift=(i+variant)%4
        choices=choices[shift:]+choices[:shift]
        data.append({"number":i,"text":text,"options":[str(c) for c in choices],"answer":str(answer)})
    return data
