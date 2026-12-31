# Botryococcus braunii — research notes for the 9:16 film

Compiled 2026-12-30 for the Orr Biologicals Shorts film. Sources were read directly
(Wikipedia API extracts, PubMed E-utilities abstracts, OpenAlex/Crossref records, GBIF
species API, YouTube Help). Each fact below has a URL and a short quote. Numbers that
are debated or that changed recently are flagged at the end.

> Tool note: the web_search / read_url tools were down during this pass, so Wikipedia,
> PubMed, OpenAlex, Crossref, GBIF and the YouTube Help page were fetched directly with
> HTTP requests. Everything quoted below was read from those pages on 2026-12-30.

---

## 0. One-paragraph summary (safe for narration)

*Botryococcus braunii* (say "bot-ree-oh-KOK-us BRAUN-ee-eye" or just "Botryococcus") is a
green colonial microalga that lives in fresh and brackish ponds and lakes worldwide. Its
colonies hold green cells in a clear, oily matrix, and that matrix can be 30–40 % of the
colony's dry weight in liquid hydrocarbons (reviews say up to 75 % in the best cases).
The best-known oils are **botryococcenes**, branched C30–C37 hydrocarbons (type B).
Cracked with hydrogen, those oils gave 67 % gasoline, 15 % jet fuel and 15 % diesel in a
1982 test. The species was named by Kützing in 1849, and fossil *Botryococcus*-type
deposits are linked to oil shales (kukersite in Estonia, torbanite). Interest spiked
after the 1970s oil shocks (US Aquatic Species Program, 1978–1996) and never produced a
commercial fuel, because the alga grows slowly (doubling times of days, not hours) and
harvesting and extraction stay expensive. Today it is a research organism for biofuels,
lubricants and specialty chemicals. It is **not** a commercial fuel crop yet.

---

## 1. What it is

| Fact | Quote / detail | Source |
| --- | --- | --- |
| Accepted name and author | "Botryococcus braunii Kütz., 1849"; Chlorophyta, class Trebouxiophyceae, order Trebouxiales, family Botryococcaceae | GBIF species/match API: https://api.gbif.org/v1/species/match?name=Botryococcus%20braunii (usageKey 2642020) |
| What it is | "Botryococcus braunii is a green, pyramid-shaped planktonic microalga that is of potentially great importance in the field of biotechnology." | https://en.wikipedia.org/wiki/Botryococcus_braunii |
| Colony size | "colonies of cells up to 100 μm (sometimes up to 500 μm) in diameter, composed of subcolonies sometimes connected via mucilaginous strings. Cells are grouped around the periphery of a thick matrix" | same |
| Cells | "6–14 μm long 4–11 μm wide, obovoid ... Cells, or small groups of cells, are embedded within a mucilaginous sheath which covers about two-thirds of the cell" | same |
| Matrix | "Colonies are held together by a lipid biofilm matrix" | same |
| Matrix colour | "The matrix is colorless, but in old colonies may be colored yellow-brown." | same |
| Where the oil is | "Much of the useful hydrocarbon oil is outside of the cell, acting as a biofilm to aggregate individual cells into colonies." | same |
| Cell wall | "a relatively thick cell wall that is accumulated from previous cellular divisions, making extraction of cytoplasmic components rather difficult." | same |
| Hydrocarbon fraction (typical) | "oils in the form of triterpenes, that are typically around 30–40% of their dry weight." | same |
| Hydrocarbon fraction (upper bound) | "Hydrocarbons can constitute up to 75% of the dry mass of B. braunii." | Banerjee et al., Crit Rev Biotechnol 2002, PMID 12405558: https://pubmed.ncbi.nlm.nih.gov/12405558/ |
| Recent measured fraction | "Hydrocarbon content was quite constant, reaching 26–28% of dry biomass" (race B, 60 L annular photobioreactors, 2026) | Biondi et al., J Appl Phycol 2026, doi:10.1007/s10811-026-03977-8 |
| Other products | hydrocarbons, exopolysaccharides (EPS) and "numerous series of characteristic ether lipids" | Metzger & Largeau 2005, PMID 15630516: https://pubmed.ncbi.nlm.nih.gov/15630516/ ; Gouveia et al. 2019, PMID 30944776 |
| Reproduction | "Reproduction occurs by the formation of autospores, typically two (sometimes four) per cell." | Wikipedia |

**Film wording that is honest:** "up to 30 to 60 percent of its dry weight" is within the
literature (typical 30–40 %, lab maxima 53–75 %). Safer narration: "often 30 to 40 percent
of its dry weight as oil — and in the lab, more." On-screen chip: "30–40 % dry weight
(typical); up to 75 % reported".

---

## 2. Hydrocarbons and the three races (A, B, L)

| Race | Hydrocarbons | Quote | Source |
| --- | --- | --- | --- |
| A | n-alkadienes and alkatrienes, odd chain lengths C23–C31 (derivatives of fatty acids) | "The A race produces alkadienes and alkatrienes (derivatives of fatty acids) wherein n is an odd number 23 through 31." | Wikipedia (Botryococcus braunii) |
| B | botryococcenes (triterpenes) C30–C37, plus methylated squalenes | "Botryococcenes are highly branched isoprenoid triterpenes having the formula CnH2n-10 ... The B race produces botryococcenes wherein n is in the range 30 through 37. Botryococcenes are the biofuels of choice for hydrocracking to gasoline-type hydrocarbons." / "triterpenoid botryococcenes and methylated squalenes" | Wikipedia; Metzger & Largeau 2005 (PMID 15630516) |
| L | a C40 tetraterpene, lycopadiene | "Race L produces the C40 tetraterpenoid hydrocarbon lycopadiene" | Thapa et al., Nat Commun 2016, doi:10.1038/ncomms11198 |
| B (Showa strain) | C30–C34 isoprenoid hydrocarbons in the Showa (Berkeley) strain, including cyclic C33 botryococcenes | "the B race, Showa (Berkeley) strain of Botryococcus braunii, which is known to produce large amounts of isoprenoid hydrocarbons ranging in carbon number from 30 to 34" | J Nat Prod 2017, doi:10.1021/acs.jnatprod.6b00934 |

**Correction to the brief:** the brief guessed "reticulene/isobotryococcene (tetraterpene
C40)" for race L. The literature says **Race L = lycopadiene (C40 tetraterpene)**.
Isotetrahydrosqualene-like compounds and "reticulene" are not the standard label for
race L. Do **not** put "reticulene" on screen for race L. Safe callout: "L — lycopadiene
(C40 tetraterpene)".

**Taxonomy update (2024):** a comparative genomics study proposes splitting the races
into three species: *Botryococcus alkenealis* (A race), *Botryococcus braunii* (B race)
and *Botryococcus lycopadienor* (L race). Source: Boland et al., PLoS ONE 2024,
doi:10.1371/journal.pone.0304144 ("This analysis suggests the three races are distinct
species ... We propose reclassification ..."). Wikipedia already says "Until 2024 it was
considered to have three races: A, B, and L., but it was then determined that these are
three separate species."
**Film wording:** say "three types — labelled A, B and L" or "three races (now proposed
as separate species)" rather than stating the split as settled fact.

---

## 3. History

| Fact | Quote / detail | Source |
| --- | --- | --- |
| Named 1849 | "Botryococcus braunii Kütz., 1849" (Kützing, 1849) | GBIF species/match API (above); also paper titles "Botryococcus braunii Kützing 1849" (Algological Studies 2005, doi:10.1127/1864-1318/2005/0115-0129) and "Botryococcus braunii Kützing" (J Biotechnol 2017, PMID 28336295) |
| Early fossil record | "Botryococcus braunii is a colonial microalga that appears early in the fossil record and is a sensitive proxy of environmental and hydroclimatic conditions." | Naafs et al., Sci Rep 2019, doi:10.1038/s41598-018-38236-5 |
| Oil shale link (claim) | "Palaeozoic Botryococcus fossils which contribute up to 90% of oil shales and approximately 1% of crude oil" | same (Sci Rep 2019) |
| Kukersite age and place | "Kukersite is a light-brown marine type oil shale of Ordovician age. It is found in the Baltic Oil Shale Basin in Estonia and North-West Russia. It is of the lowest Upper Ordovician formation, formed some 460 million years ago." | https://en.wikipedia.org/wiki/Kukersite |
| Kukersite source organism (modern view) | "The principal organic component of kukersite is telalginite, derived from the fossil green alga Gloeocapsomorpha prisca, which has affinities with the modern cyanobacterium Entophysalis major" | Wikipedia Kukersite; same in https://en.wikipedia.org/wiki/Oil_shale_in_Estonia |
| Estonia's use | "direct and indirect use of oil shale still generates about half of Estonia's electricity. About half of mined oil shale is used to produce shale oil" | https://en.wikipedia.org/wiki/Oil_shale_in_Estonia |
| Torbanite | "Organic matter (telalginite) in torbanite is derived from lipid-rich microscopic plant remains similar in appearance to the fresh-water colonial green alga Botryococcus braunii." | https://en.wikipedia.org/wiki/Torbanite |
| Coorongite | Natural dried residue of a *B. braunii* bloom (Coorong, South Australia); studied as a modern analogue of torbanite: "its naturally occurring residue known as coorongite was pyrolyzed" | Garciano et al., Energy Fuels 2012, doi:10.1021/ef300451s |
| 1973 oil shock → US programme | "Interest in the application of algae for biofuels was rekindled during the oil embargo and oil price surges of the 1970s, leading the US Department of Energy to initiate the Aquatic Species Program in 1978." | https://en.wikipedia.org/wiki/Algae_fuel |
| Aquatic Species Program | "launched in 1978 by President Jimmy Carter and was funded by the United States Department of Energy ... The research program was discontinued in 1996." $25.05 million over its life. | https://en.wikipedia.org/wiki/Aquatic_Species_Program ; Algae fuel |
| ASP verdict on Botryococcus | "the A-strain of Botryococcus braunii did not function well as a feedstock for lipid-based fuel production due to its slow growth (one doubling every 72 hours)." ASP also found its oil was mostly C29–C34 aliphatic hydrocarbons, not the C18 fatty acids wanted for biodiesel. | https://en.wikipedia.org/wiki/Botryococcus_braunii (citing the 1998 ASP close-out report) |
| Early hydrocracking test | "Hydrocarbon oils of the alga Botryococcus braunii, extracted from a natural 'bloom' of the plant, have been hydrocracked to produce a distillate comprising 67% gasoline fraction, 15% aviation turbine fuel fraction, 15% diesel fuel fraction, and 3% residual oil." | Hillen, Pollard, Wake & White, Biotechnol Bioeng 1982, doi:10.1002/bit.260240116 |
| Japan | Strong, continuous research base: B-race "Showa (Berkeley)" strain used worldwide (J Nat Prod 2017); NIES/University of Tsukuba mutant lines (Ioki et al. 2012, PMID 21906932); desiccation-tolerance work (Demura et al. 2018, PMID 30651303); Kumamoto University nanosecond pulsed-electric-field extraction (Guionet et al. 2017, PMID 28228843); University of Tokyo/CREST triterpene biosynthesis (Nat Commun 2016; PNAS 2011, doi:10.1073/pnas.1106222108); 2026 review with University of Tokyo co-author. Natural blooms recorded in Japanese reservoirs (doi:10.1016/j.proenv.2012.05.003). | as listed |
| Modern research | Texas A&M (Devarenne) race A/B work and genomes (doi:10.1371/journal.pone.0304144); Wageningen/AlgaePARC productivity models (doi:10.1016/j.biortech.2021.125653); Murdoch University attached growth + milking (doi:10.1016/j.algal.2023.103156; doi:10.1016/j.scitotenv.2024.171734); 2026 iScience review (doi:10.1016/j.isci.2025.114534). | as listed |

**Not verified:** a specific Japanese national project name (e.g. "Earth 2001", NEDO
project dates) could not be confirmed from a primary source in this pass. Do not name
one on screen. The verified Japanese facts above are enough for the history section.

**Honest kukersite wording:** "Kukersite, the Ordovician oil shale of Estonia, is
fossil algal rock. Most geologists now credit a different alga-like organism,
*Gloeocapsomorpha prisca*, but it sits in the same family of oil-shale deposits long
linked to *Botryococcus*." Older sources (and many popular articles) say kukersite is
fossil *Botryococcus braunii*; the modern Wikipedia line says *Gloeocapsomorpha prisca*.
The film should say "fossil algal oil shale" and mention the link without overclaiming.

---

## 4. Habitat and growth

| Fact | Quote | Source |
| --- | --- | --- |
| Water bodies | "occurs worldwide in both freshwater and brackish water environments" | Demura et al. 2018, doi:10.1186/s13068-018-1331-5 (PMID 30651303) |
| Lakes / estuaries | "can be found in temperate or tropical oligotrophic lakes and estuaries, and will bloom when in the presence of elevated levels of dissolved inorganic phosphorus." | Wikipedia |
| Distribution | Cosmopolitan; natural blooms in lakes and reservoirs (e.g. Japan, doi:10.1016/j.proenv.2012.05.003). | as listed |
| Survival | "Both strains survived through 6- and 8-month desiccation treatments ... desiccation-treated cells of B. braunii gained tolerance to extreme temperature shifts (40 °C and −20 °C) ... Extracellular substances such as polysaccharides and hydrocarbons seem to confer the desiccation tolerance." | Demura et al. 2018 |
| Optimal lab growth (one strain) | "temperature of 23 °C, a light intensity of 60 W/m2, with a light period of 12 hours per day, and a salinity of 0.15 molar NaCl"; grown in Chu 13 medium | Wikipedia |
| Slow growth / doubling | "The algal cells ... Depending on the growing conditions, the cell doubling time can be up to 6 days or more, which is a slow growth rate in comparison with other microalgae." | Morales-de la Cruz et al., J Biotechnol 2017, PMID 28336295 (doi:10.1016/j.jbiotec.2017.03.008) |
| ASP figure | A-strain: one doubling every 72 h (3 days); later work (Qin) reduced to 48 h in optimal conditions | Wikipedia (citing 1998 ASP report) |
| Productivity in a 60 L photobioreactor | "biomass productivities were rather low, with a maximum average of about 120 mg L−1 day−1 ... The main weaknesses emerged were sensitivity to high light coupled to low temperatures and susceptibility to contamination by competing phototrophs." | Biondi et al., J Appl Phycol 2026, doi:10.1007/s10811-026-03977-8 |
| Strain comparison | "Biomass productivity was highest for AC768 strain with 1.8 g L−1 day−1" (lab-scale, selected strains) | J Biotechnol 2017, PMID 28336295 |
| Model maxima | "biomass productivity, 1.3 g L−1 d−1; hydrocarbon productivity, 1.5 mg L−1 d−1; colony size, 320 µm" (predicted maxima, race B Showa) | Tibocha-Bonilla et al. / Bioresour Technol 2021, doi:10.1016/j.biortech.2021.125653 (PMID 34330006) |
| Tolerates high CO2 | Hydrocarbon productivity studied at 5 % and 10 % CO2 | Bioresour Technol 2012 (PMID 21906932 area; grep line 2161) |
| Competition / contamination | Susceptible to contamination by competing phototrophs (2026); blooms can be toxic to other organisms and fish through free fatty acids | Biondi 2026; Wikipedia |

---

## 5. Refinement: harvest, dewater, extract, crack

| Step | Quote / detail | Source |
| --- | --- | --- |
| Harvest / dewater | The alga grows as colonies (up to ~100–500 µm) and flocculates/settles in blooms; standard microalgae harvest = flocculation / settling / centrifugation / membrane; no single low-cost method is established for B. braunii at scale. The 2026 PBR paper notes higher productivities are needed "for an economically sustainable large-scale production". | Biondi 2026; Nazloo et al. 2024 (PMID 38508258) |
| Extraction difficulty | "a relatively thick cell wall that is accumulated from previous cellular divisions, making extraction of cytoplasmic components rather difficult. Much of the useful hydrocarbon oil is outside of the cell" | Wikipedia |
| Solvent extraction | Hexane has long been used to separate the oils from the matrix with minimal cell damage | Wikipedia (Extraction of oils section) |
| Electric ("pulse") extraction | "nanosecond pulsed electric fields (nsPEF) with 80 ns duration and 20-65 kV/cm ... extraction was carried out on the algae matrix rather than the cells" — offered as "a novel method applicable for fast and continues hydrocarbon extraction process at low energy cost" | Guionet et al., Biotechnol Biofuels 2017, doi:10.1186/s13068-017-0724-1 |
| "Milking" (non-destructive) | "In the milking process, hydrocarbons in the extracellular matrix of the algae are repetitively extracted without the need for cell harvesting, dewatering, disruption, and purification of the metabolites, thereby reducing downstream processing costs ... the algae ... can act only as light-driven catalysts to convert CO2 into hydrocarbons that accumulate externally in the medium." | Ennaceri et al., Algal Research 2023, doi:10.1016/j.algal.2023.103156 |
| Milking TEA | Techno-economic analysis of milking exists (Chaudry, Bahri & Moheimani, Algal Research 2018, doi:10.1016/j.algal.2018.02.011); abstract not retrievable here, so quote no number. | OpenAlex record |
| Switchable solvents / sustainable recovery | 2026 review highlights "sustainable, non-destructive methods such as milking and switchable solvents, which reduce energy demands and preserve cell viability." | Russell et al., iScience 2026, doi:10.1016/j.isci.2025.114534 |
| Cracking / hydrocracking to fuels | 1982: hydrocracking a natural bloom oil gave "67% gasoline fraction, 15% aviation turbine fuel fraction, 15% diesel fuel fraction, and 3% residual oil" | Hillen et al. 1982, doi:10.1002/bit.260240116 |
| Catalytic upgrading | "The major product from CC ... was highly aromatic gasoline, while the product from HC was half-isoparaffinic/olefinic kerosene ... the product from HT/HC was kerosene and its average number was 11, with more than 80 wt% being isoparaffinic." | Kimura et al. 2012, doi:10.1155/2012/637125 |
| Aviation-range hydrocracking | "Hydrocracking of algae oil to aviation fuel-ranged hydrocarbons over NiMo-supported catalysts" (Liu, Murata, Inaba, Catal Today 2018, doi:10.1016/j.cattod.2018.07.047) — abstract not in OpenAlex; title-level only. | Crossref/OpenAlex |
| Pyrolysis (alternative) | Naturally dried residue (coorongite) pyrolysed gave n-alkanes/alkenes C9–C21, ketones, aromatics; thermal degradation range 135–547 °C in a TGA study | Garciano 2012 (doi:10.1021/ef300451s); ACS Omega 2023 (PMID 36910946) |

**Cracking temperature:** the brief guessed "~400 °C". No specific hydrocracking temperature
was confirmed from a primary abstract in this pass. Do not state a number on screen. Say
"heat and hydrogen, over a catalyst" or "hydrocracking with hydrogen over a catalyst".
(Thermal pyrolysis of the dried residue spans roughly 135–547 °C, which is a different
process; the ACS Omega 2023 pyrolysis study used 350, 450 and 550 °C.)

---

## 6. Applications and honest outlook

| Point | Quote / detail | Source |
| --- | --- | --- |
| Fuels | Gasoline, jet/aviation turbine fuel, diesel fractions from hydrocracking; "botryococcenes are the biofuels of choice for hydrocracking to gasoline-type hydrocarbons" | Hillen 1982; Wikipedia |
| High-value markets | "suitable for use as energy-rich compounds for biofuel applications, but also for high-value markets, like cosmetics" | Biondi et al. 2026 |
| Bioproducts | "co-production of fuels and high-value compounds"; exopolysaccharides (EPS) and "biopolymer building blocks" | iScience 2026 review; Gouveia 2019; J Biotechnol 2017 |
| Specialty chemicals / feedstocks | "B. braunii converts simple inorganic compounds and sunlight to potential hydrocarbon fuels and feedstocks for the chemical industry." | Banerjee et al. 2002, PMID 12405558 |
| Carbon capture interest | "light-driven catalysts to convert CO2 into hydrocarbons that accumulate externally" | Ennaceri 2023 |
| Not commercial | "for an economically sustainable large-scale production, even considering only high-value applications, higher biomass/component productivities would be necessary." | Biondi et al. 2026 |
| Not commercial (ASP) | "Even in the best-case scenario, it was estimated that unextracted algal oil would cost $59–186 per barrel, while petroleum cost less than $20 per barrel in 1995." | https://en.wikipedia.org/wiki/Algae_fuel |
| Industry pullback | "In December 2022, ExxonMobil, the last large oil company to invest in algae biofuels, ended its research funding." "Most researchers believe that large scale production of biofuels is either 'a decade, and more likely two decades, away.'" | https://en.wikipedia.org/wiki/Algae_fuel |
| Current stage | Reviews (2024, 2026) still call for "further research ... to ascertain the viability of large-scale implementation"; work is lab / pilot / photobioreactor scale (e.g. 60 L annular reactors). | Nazloo 2024; Biondi 2026 |
| Lubricants | No primary source retrieved specifically for B. braunii lubricants in this pass. Isoalkane-rich hydrocracked oil is chemically similar to synthetic lubricant base stocks; treat "lubricants" as a *potential* application, not a demonstrated product. | flag |

---

## 7. Pronunciation

- *Botryococcus*: "bot-ree-oh-KOK-us" (stress on KOK). Greek *botrys* = bunch of grapes
  (the colony looks like a grape cluster), *kokkos* = grain/berry.
- *braunii*: "BRAUN-ee-eye" (named for the botanist Alexander Braun; some say
  "BRAW-nee-eye").
- In narration: say the full name once slowly, then "Botryococcus". Avoid "bot-rye-oh-KOK-us".

---

## 8. YouTube synthetic / altered content disclosure (checked 2026-12-30)

Source: YouTube Help, "Disclosing use of GenAI content",
https://support.google.com/youtube/answer/14328491 (title on page: "Disclosing use of
GenAI content").

Quotes:
- "We require creators to disclose AI-generated or altered content that seems realistic.
  Creators can make this disclosure during the upload process."
- "Creators must disclose GenAI content that: Makes a real person appear to say or do
  something they didn't do. Alters footage of a real event or place. Generates a
  realistic scene that didn't actually occur. Creates music that's the main focus of the
  video."
- "Realistic AI content and meaningful changes require disclosure, while non-realistic or
  minor edits don't."
- "Creators don't need to disclose non-realistic content that's made with AI, or edits to
  realistic content that are minor."
- Label: in YouTube Studio, upload → Attributes → "AI use" → select Yes. YouTube then adds
  a label on the player.

**What this means for the film:**
1. The photoreal 3D renders (reactor interior, cell colony, refinery cutaway) are
   realistic scenes that did not actually occur as filmed footage — but they are clearly
   CG illustrations of a process, not a real event or place. To stay honest and safe,
   on-screen tag them "ILLUSTRATIVE 3D RENDER" (as the spirulina film did) and set
   **"AI use: Yes"** in Studio if the renders are AI-assisted or look like real places.
   This is a decision for Cameron at upload; the film's end card and README should say so.
2. The narration voice is synthetic (Kokoro-82M, Apache-2.0). Disclose it on screen
   ("Synthetic narration") and in the description.
3. The music is an original synthesised score (not AI-generative-model music, not a
   chart song). If a generative music model is used, "AI generated music" must be
   disclosed when it is the main focus. With an original code-synthesised score, no
   third-party music licence is needed; still record it in credits.md.
4. No platform can promise a film "will not flag as AI". The honest path: real footage
   for real-world shots, 3D labelled as illustrative, no faked real events.

---

## 9. Search keywords and YouTube suggestions

Checked YouTube autocomplete (`suggestqueries.google.com/complete/search?ds=yt`) on
2026-12-30:
- "botryococcus" → only "botryococcus braunii" (low search volume; the name itself is
  the keyword).
- "algae oil" → "algae oil cooking", "algae oil benefits", "algae oil vs fish oil",
  "algae oil steak", "algae oil vs avocado oil", "algae oil supplement", "algae oil
  production" (mostly the cooking oil; avoid implying supplement claims).
- "algae biofuel" → "algae biofuel production process", "algae biofuel production",
  "algae biofuel reactor", "algal biofuel", "algae biofuel working model", "algae
  biofuel project".
- "microalgae fuel" → "microalgae biofuel production", "microalgae biofuel",
  "microalgae oil".

Suggested hashtags/keywords: #BotryococcusBraunii #AlgaeBiofuel #Microalgae #AlgaeOil
#Biofuel #GreenCrude #RenewableEnergy #Photobioreactor #Algae #Biotechnology
(plus "algae fuel", "algal biofuel", "microalgae oil", "Botryococcus", "green crude").
"Green crude" is a real term used in the industry (e.g. "Simple Extraction Method of
Green Crude from Natural Blue-Green Microalgae", 2011, doi:10.3384/ecp11057530).

---

## 10. Caveats and flagged items

1. **Hydrocarbon %:** typical 30–40 % dry weight (Wikipedia; 26–28 % measured in a 2026
   PBR run); "up to 75 %" is the classic review upper bound (Banerjee 2002); a 2021
   Mg-limitation study reached "up to 53 % DCW" lipid. Use "30–40 %, up to 75 % in lab
   reports" rather than one flat number.
2. **Kukersite origin:** modern sources credit *Gloeocapsomorpha prisca* (Wikipedia) while
   popular and older sources say *Botryococcus*. The film should say "fossil algal oil
   shale linked to Botryococcus" and not claim it is literally fossil *B. braunii*.
   Torbanite/coorongite are the closer *Botryococcus* examples.
3. **Races vs species:** 2024 genomics paper proposes three separate species
   (*B. alkenealis*, *B. braunii*, *B. lycopadienor*). Say "three types (A, B, L)" or
   "races, now proposed as separate species".
4. **Race L product:** lycopadiene (C40 tetraterpene), not "reticulene".
5. **Cracking temperature:** not confirmed; do not put a °C figure on screen.
6. **Japan:** verified Japanese institutions/strains are listed above; no national project
   name confirmed, so do not name one.
7. **Lubricants:** plausible but not confirmed by a primary source here; label as
   potential.
8. **"AI flag" promise:** impossible to guarantee; follow the disclosure section.
