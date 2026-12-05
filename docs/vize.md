# Produktová vize

**Verze:** 0.1\
**Stav:** potvrzená\
**Datum potvrzení:** 24. 11. 2026

## 1. Co vytváříme

Vytváříme webovou hru pro děti ve věku 5--8 let, jejímž cílem je obecný
rozvoj české slovní zásoby.

Hra je navržena tak, aby ji dítě mohlo hrát samostatně, bez nutnosti
asistence rodiče.

První použití je zamýšleno pro konkrétní dítě, produkt ale nemá být
omezen pouze na něj.

## 2. Jazyk a obsah

-   Jazykem MVP je čeština.
-   Další jazyky nejsou součástí aktuálního rozsahu.
-   Hra rozvíjí širší slovní zásobu. Obsah se nemusí omezovat pouze na
    podstatná jména; může zahrnovat také slovesa, přídavná jména a další
    druhy slov či pojmů.
-   Konkrétní slova a jejich zařazení do kategorií budou vybrány
    společně v další fázi.

## 3. Kategorie

-   Na začátku aplikace dítě uvidí seznam témat/kategorií.
-   Dítě si samo vybere kategorii, kterou chce procvičovat.
-   MVP bude obsahovat přesně 10 připravených kategorií.
-   Každá kategorie bude obsahovat přesně 16 slov.
-   Konkrétní názvy kategorií a jejich slova zatím nejsou určeny.
-   V budoucnu bude možné přidávat další kategorie; jejich přidávání
    není součástí aktuálně definovaného rozsahu MVP.

## 4. Základní herní princip

Hru lze hrát dvěma způsoby a dítě nebo rodič si vybere na obrazovce
tématu před začátkem kola:

-   **Podle slova** – hra vysloví a zobrazí hledané slovo, například
    „Kde je traktor?“. Dítě hledá odpovídající obrázek.
-   **Podle popisu** – hra vysloví a zobrazí popis hledaného slova.
    Hledané slovo se před odpovědí neřekne ani neukáže.

Protože dítě ještě nemusí umět číst, hra každé zadání vysloví česky.
Současně zobrazí jeho psanou podobu. Dítě může zadání opakovaně
přehrát.

## 5. Herní deska

-   Herní deska má podobu matice 4 × 4.
-   Obsahuje 16 obrázkových kartiček odpovídajících 16 slovům vybrané
    kategorie.
-   Při zahájení hry se obrázky náhodně rozmístí.
-   Pořadí zadávaných slov je náhodné.
-   Při každém novém spuštění kategorie se vygeneruje nové náhodné
    pořadí všech 16 slov.
-   Po vyřešení kartičky zůstává na svém původním místě.
-   Vyřešená kartička se označí jako neaktivní a dítě ji již nemůže
    znovu vybrat.
-   Na místo neaktivní kartičky se nedoplňuje žádná jiná kartička.

## 6. Průběh odpovědi

### 6.1 Správná odpověď

Po správném výběru hra:

1.  oznámí dítěti, že odpovědělo správně,
2.  přehraje GIF s animací,
3.  řekne jednu věc, kterou můžeme s daným slovem dělat,
4.  po dokončení GIFu i hlasové informace počká 3 sekundy a automaticky
    přejde na další hádání.

### 6.2 Nesprávná odpověď

Po nesprávném výběru hra vyzve dítě, aby to zkusilo znovu. V režimu
**Podle popisu** přehraje další popis; v režimu **Podle slova** nechá
stejné slovo a po druhém omylu přehraje zajímavost jako nápovědu.
Špatně vybranou kartičku nikdy nepojmenuje.

-   Dítě má maximálně 3 pokusy na dané slovo.
-   Pokud dítě neuhodne slovo ani na třetí pokus, hra mu oznámí, že
    dostane nové slovo.
-   Hra následně ukáže správný obrázek.
-   Správné slovo vysloví a zároveň zobrazí jeho psanou podobu.
-   Přehraje GIF s animací a řekne jednu věc, kterou můžeme s daným
    slovem dělat.
-   Po dokončení GIFu i hlasové informace počká 3 sekundy a automaticky
    přejde na další hádání.

## 7. Dokončení kategorie

Kartička se stává neaktivní v obou případech:

-   dítě slovo uhodne,
-   dítě slovo neuhodne ani na třetí pokus a hra mu ukáže správnou
    odpověď.

Dítě vyhrává ve chvíli, kdy jsou všechna slova v kategorii buď uhodnuta,
nebo označena jako neaktivní po třech neúspěšných pokusech.

Po dokončení kategorie se zobrazí oslavná animace. Její konkrétní podoba
bude navržena později.

## 8. Ukončení hry

Hru lze kdykoliv ukončit. Po ukončení se aplikace vrátí do menu.

## 9. Vizuální směr

Dosavadní preference pro budoucí grafický návrh:

-   přehlednější a čistší vizuální styl,
-   ručně kreslené ilustrace s křížovým šrafováním a jemnou akvarelovou barvou na papíře ve stylu staré encyklopedie; kresba je stará, ale zobrazované stroje jsou moderní.

Jde o preferovaný směr, nikoliv o dokončený nebo definitivně schválený
grafický návrh. Konkrétní podoba obrazovek a ilustrací bude řešena v
další fázi.

## 10. Technologická poznámka

GIFy bude připravovat MCP server, který bude napojený na hru.

Podrobnosti integrace a technická architektura budou definovány
samostatně v další fázi.

## 11. Rozsah MVP

MVP bude obsahovat:

-   základní herní princip popsaný v tomto dokumentu,
-   výběr z 10 připravených kategorií,
-   16 slov a odpovídajících obrázkových kartiček v každé kategorii.

Konkrétní seznam funkcí nad rámec tohoto popisu není tímto dokumentem
stanoven. Tento dokument proto nepředpokládá ani nedefinuje například
skóre, profily, statistiky nebo rodičovskou sekci.

## 12. Otevřené oblasti pro další fáze

Následující oblasti zůstávají záměrně nedořešené:

-   názvy 10 kategorií a výběr 16 slov pro každou kategorii,
-   konkrétní obrázky pro jednotlivá slova,
-   obsah a podoba GIFů a hlasových informací,
-   konkrétní podoba oslavné animace,
-   detailní grafický návrh obrazovek,
-   technická architektura a podrobnosti napojení MCP serveru.

------------------------------------------------------------------------

*Dokument zachycuje potvrzenou produktovou vizi verze 0.1. Nevyřešené
detaily nejsou doplněny odhadem a budou upřesněny společně v
navazujících fázích.*
