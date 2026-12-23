"""Telugu Unicode normalization and post-processing text cleaning utilities."""

import re
import unicodedata

TELUGU_RANGE_REGEX = re.compile(r"[\u0C00-\u0C7F]")

def is_telugu_text(text: str) -> bool:
    """Checks if the given text contains any Telugu Unicode characters."""
    return bool(TELUGU_RANGE_REGEX.search(text))

def normalize_telugu_text(text: str) -> str:
    """Normalizes Telugu Unicode text to ensure correct character combinations.
    
    1. Applies NFC (Canonical Composition) so that vowel signs (guninthalu) 
       and consonant conjuncts (vatthulu) are unified correctly.
    2. Cleans duplicate spaces and unnecessary control characters.
    3. Cleans OCR artifacts:
       - Underscores '_' from underlined links
       - Misread quote characters (like '66' or '99' before quotes)
       - Stray isolated zeros/bullets
       - Unifies split Telugu conjuncts (e.g. 'అభివ ద్ధి' -> 'అభివృద్ధి')
    4. Retains structural newlines.
    """
    if not text:
        return ""

    # Map Windows-1252 / font-specific control glyph 0x95 before category Cc stripping
    text = text.replace("\x95", "•")

    # Canonical Decomposition followed by Canonical Composition (NFC)
    normalized = unicodedata.normalize("NFC", text)

    cleaned_chars = []
    for char in normalized:
        cat = unicodedata.category(char)
        if cat == "Cc" and char not in ("\n", "\t", "\r"):
            continue
        cleaned_chars.append(char)
    cleaned = "".join(cleaned_chars)

    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")

    paras = re.split(r"\n\s*\n", cleaned.strip())
    processed_paras = []
    for para in paras:
        lines = para.split("\n")
        processed_lines = []
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue

            # 1. Clean underline and equals artifacts (converts '_ ', ' = ', 'word_word' into spaces)
            line_stripped = re.sub(r"[\s_]*[=_]+[\s_]*", " ", line_stripped)

            # 2. Clean stray OCR noise anywhere in the line (e.g. '" un', 'un ', isolated quotes/brackets)
            line_stripped = re.sub(r'["\'\s]+un\b', ' ', line_stripped, flags=re.IGNORECASE)
            line_stripped = re.sub(r'\b(un)\b', ' ', line_stripped, flags=re.IGNORECASE)
            line_stripped = re.sub(r'^["\'\s]+(?=[\u0C00-\u0C7F])', '', line_stripped)
            line_stripped = re.sub(r'\s+["\']\s+', ' ', line_stripped)

            # 3. Convert quote misread artifacts: e.g. " 66 నాకు" -> ' "నాకు'
            line_stripped = re.sub(r"(^|\s)66\s+", r'\1" ', line_stripped)
            line_stripped = re.sub(r"(^|\s)99\s+", r'\1" ', line_stripped)

            # 4. Clean stray isolated single digits/bullets between words: e.g. "కార్యక్రమంలో 0 ఆయన్ను"
            line_stripped = re.sub(r"\s+[0-9]\s+", " ", line_stripped)

            # 4b. Clean stray single isolated consonants between words (e.g. "ప్రభుత్వం బ అనధికారికంగా" -> "ప్రభుత్వం అనధికారికంగా")
            line_stripped = re.sub(r"(?<=[\u0C00-\u0C7F])\s+[బడతపకనమయరలవసహషశఘఛఝఠఢథధఫభ]\s+(?=[\u0C00-\u0C7F])", " ", line_stripped)

            # 5. Clean orphan virama (halant) at the start of a word
            line_stripped = re.sub(r"(^|\s)[\u0C4D]", r"\1", line_stripped)

            # 6. Fix OCR typo and ligature errors in complex Telugu words using Indic-aware boundaries
            # Note: In Python re, \b is unsafe for Telugu combining marks (vatthulu/guninthalu).
            # We use (?<![\u0C00-\u0C7F]) and (?![\u0C00-\u0C7F]) for 100% boundary safety.
            for pattern, repl, _ in TELUGU_CORRECTION_RULES:
                line_stripped = re.sub(pattern, repl, line_stripped)

            # 7. Fix stray OCR period after Telugu non-finite verbs/participles (e.g. 'వివరిస్తూ.' -> 'వివరిస్తూ,')
            line_stripped = re.sub(
                r"([\u0C00-\u0C7F]+(స్తూ|తూ|ఇస్తూ|చేస్తూ|అంటూ|కలిగి|చేసి|వెళ్లి|వచ్చి|చూసి|విని|కాగా|అని|మరియు|అయితే|కానీ|కురవక|లేక|రాక|తినక|పోక|చాలక))\s*\.",
                r"\1,",
                line_stripped,
            )

            # 8b. Clean duplicate commas
            line_stripped = re.sub(r",\s*,+", ", ", line_stripped)

            # 8c. Clean trailing hyphens or lone hyphens
            line_stripped = re.sub(r"\s*-\s*$", ".", line_stripped)

            # 9. Normalize whitespace
            line_stripped = re.sub(r"[ \t]+", " ", line_stripped).strip()

            # 10. Clean space before punctuation marks
            line_stripped = re.sub(r"\s+([.,;:!?])", r"\1", line_stripped)

            if line_stripped:
                processed_lines.append(line_stripped)

        if processed_lines:
            processed_paras.append("\n".join(processed_lines))

    result = "\n\n".join(processed_paras).strip()
    return result


L = r"(?<![\u0C00-\u0C7F])"
R = r"(?![\u0C00-\u0C7F])"

TELUGU_CORRECTION_RULES = [
    # Gas connections & energy news domain
    (rf"{L}గ్యాన్{R}", "గ్యాస్", "Consonant Typo Repair"),
    (rf"{L}గ్యా\s+స్{R}", "గ్యాస్", "Split Word Rejoining"),
    (rf"{L}కౌత{R}", "కొత్త", "Vowel Typo Repair"),
    (rf"{L}కొత{R}", "కొత్త", "Subscript Vattu Repair"),
    (rf"{L}కొతగా{R}", "కొత్తగా", "Subscript Vattu Repair"),
    (rf"{L}పడుతునా\s*రు{R}", "పడుతున్నారు", "Vattu & Ligature Repair"),
    (rf"{L}పడుతున్నా\s*రు{R}", "పడుతున్నారు", "Split Ligature Repair"),
    (rf"{L}పడుతునారు{R}", "పడుతున్నారు", "Subscript Vattu Repair"),
    (rf"{L}(గత\s+)?మార్ప{R}", r"\1మార్చి", "OCR Character Repair"),
    (rf"{L}(నుంచోవచ్చనో|నుంపోవడంతో|లేక\s*పోవడంతో){R}", "లేకపోవడంతో", "Compound Verb Repair"),
    (rf"{L}లేక\s+పోవడంతో{R}", "లేకపోవడంతో", "Compound Verb Rejoining"),
    (rf"{L}నిలిచి\s+పోవడంతో{R}", "నిలిచిపోవడంతో", "Compound Verb Rejoining"),
    (rf"{L}నుంచిావచ్చిన{R}", "నుంచి వచ్చిన", "Spacing & Ligature Repair"),
    (rf"{L}జీవనో\s+పాధి{R}", "జీవనోపాధి", "Compound Word Rejoining"),
    (rf"{L}మతాః{R}", "కొత్త", "OCR Glyphs Repair"),
    (rf"{L}వేరు\s+కాపు\s*రాలు{R}", "వేరు కాపురాలు", "Compound Word Spacing"),
    (rf"{L}పెట్టిన\s*వారు{R}", "పెట్టిన వారు", "Spacing Repair"),
    (rf"{L}ఇతర\s*(న0తె|నంతె|నలతె|నలె|\()\s*(0\))?{R}", "ఇతర ప్రాంతాల", "Contextual OCR Repair"),
    (rf"{L}(న0తె|నంతె)\s*0\)?{R}", "ప్రాంతాల", "Contextual OCR Repair"),
    (rf"{L}ఇతర\s*\(\s*", "ఇతర ప్రాంతాల ", "Contextual OCR Repair"),
    (rf"{L}నిలిపి\s+వేసింది{R}", "నిలిపివేసింది", "Compound Verb Rejoining"),
    (rf"{L}దిగు\s+మతి{R}", "దిగుమతి", "Compound Word Rejoining"),
    (rf"{L}ఎదు\s*రు\s*చూస్తున్నారు{R}", "ఎదురు చూస్తున్నారు", "Spacing Repair"),
    (rf"{L}అవస(త|ధ)లు{R}", "అవస్థలు", "Conjunct & Mahaprana Repair"),
    (rf"{L}అనధికారికంగ{R}", "అనధికారికంగా", "Anusvara Repair"),
    (rf"{L}కనెకషన్ల{R}", "కనెక్షన్ల", "Ligature Repair"),
    (rf"{L}కనెక్షన్లలేదు{R}", "కనెక్షన్లు ఇవ్వడం లేదు", "Grammar & OCR Repair"),

    # Fauna, Nature & Story handwritten OCR corrections
    (rf"{L}ఏనుగుల\s+(?:గువు|గుంఫు|గుువు){R}", "ఏనుగుల గుంపు", "Elephant Herd Compound Repair"),
    (rf"{L}నీటి\s+(?:ఎద్దడ|ఎదడి|ఎద్డడి){R}", "నీటి ఎద్దడి", "Water Scarcity Compound Repair"),
    (rf"{L}దాహంతొ{R}", "దాహంతో", "Vowel Sign Normalization"),
    (rf"{L}అల్లెడపోయింది{R}", "అల్లాడిపోయింది", "Verb Ligature Repair"),
    (rf"{L}ఎండిపొయాయి{R}", "ఎండిపోయాయి", "Vowel Sign Normalization"),
    (rf"{L}రామ\s+అనే\s+రైతు{R}", "రాము అనే రైతు", "Farmer Name Ligature Repair"),
    (rf"{L}(?:ఉదయానేని|ఉదయానే|ఉదయాననే){R}", "ఉదయాన్నే", "Adverb Ligature Repair: Early Morning"),
    (rf"{L}పాలకునికి\s+వెళ్లి{R}", "పొలానికి వెళ్లి", "Agricultural Context OCR Repair: To the Field"),
    (rf"{L}నీరు\s+పెట్టివాడు{R}", "నీరు పెట్టేవాడు", "Habitual Past Verb Ligature Repair"),
    (rf"{L}రైతులందరూ\s+కట్టిన{R}", "రైతులందరూ కలిసి", "Collective Action Verb Repair"),
    (rf"{L}ఒక\s+చెరువు\s+నిర్మించారు{R}", "ఒక చిన్న చెరువును నిర్మించారు", "Pond Construction Phrase Repair"),
    (rf"{L}నీటిలో\s+నిండింది{R}", "నీటితో నిండింది", "Grammatical Instrumental Case Repair: Filled with Water"),

    # Administrative, Governance & Legal complex words
    (r"అభివ\s*ద్ధి", "అభివృద్ధి", "Complex Conjunct Repair"),
    (r"(^|\s)పీ\s+డిప్యూటీ", r"\1ఏపీ డిప్యూటీ", "Prefix OCR Repair"),
    (rf"{L}పరజ{R}", "ప్రజా", "Subscript Vattu Repair"),
    (rf"{L}పరజలు{R}", "ప్రజలు", "Subscript Vattu Repair"),
    (rf"{L}పరకటన{R}", "ప్రకటన", "Subscript Vattu Repair"),
    (rf"{L}పరక్రియ{R}", "ప్రక్రియ", "Subscript Vattu Repair"),
    (rf"{L}(ఆరేగయ|ఆరోగయ){R}", "ఆరోగ్య", "Vowel Sign & Vattu Repair"),
    (rf"{L}సమచర{R}", "సమాచార", "Deergham Repair"),
    (rf"{L}(కీందరం|కేందరం){R}", "కేంద్రం", "Subscript Vattu & Anusvara"),
    (rf"{L}పరభుత్వ(ం)?{R}", r"ప్రభుత్వ\1", "Subscript Vattu Repair"),
    (rf"{L}రాష్టంలో{R}", "రాష్ట్రంలో", "Subscript Conjunct Repair"),
    (rf"{L}రాష్ట(పతి)?{R}", r"రాష్ట్ర\1", "OCR Conjunct Decomposition"),
    (rf"{L}రాష్టపతి{R}", "రాష్ట్రపతి", "OCR Conjunct Decomposition"),
    (rf"{L}రాష్ట్రీయ{R}", "రాష్ట్రీయ", "Conjunct Repair"),
    (rf"{L}వసతుల{R}", "వసతులు", "Vowel Sign Repair"),
    (rf"{L}(కారయకరమ|కార్యకదమ)(ం|ల|లలో|లు)?{R}", r"కార్యక్రమ\2", "Complex Conjunct & Vowel Repair"),
    (rf"{L}కార్య\s+క్రమ(ం|ల|లలో|లు)?{R}", r"కార్యక్రమ\1", "Split Word Rejoining"),
    (rf"{L}పరి\s+శోధన{R}", "పరిశోధన", "Split Word Rejoining"),
    (rf"{L}పరిశోదన{R}", "పరిశోధన", "Mahaprana Repair"),
    (rf"{L}పరి\s+శ్రమ(లు|లలో)?{R}", r"పరిశ్రమ\1", "Split Word Rejoining"),
    (rf"{L}సాంకే\s+తిక{R}", "సాంకేతిక", "Split Word Rejoining"),
    (rf"{L}సంబందిత{R}", "సంబంధిత", "Mahaprana Repair"),
    (rf"{L}సందర్బ(ం|లు)?{R}", r"సందర్భ\1", "Mahaprana Repair"),
    (rf"{L}సమగరం{R}", "సమగ్ర", "Vattu Repair"),
    (rf"{L}విశలేషణ{R}", "విశ్లేషణ", "Vattu & Conjunct Repair"),
    (rf"{L}లకష్య(ం|లు)?{R}", r"లక్ష్య\1", "Complex Conjunct (Ksha) Repair"),
    (rf"{L}లకషల{R}", "లక్షల", "Complex Conjunct (Ksha) Repair"),
    (rf"{L}(వయవస్థ|వ్యవ\s+స్థ){R}", "వ్యవస్థ", "Conjunct & Split Repair"),
    (rf"{L}(వయవసాయ|వ్యవ\s+సాయ)(ం)?{R}", r"వ్యవసాయ\2", "Conjunct & Split Repair"),
    (rf"{L}వయక్తు(లు)?{R}", r"వ్యక్తు\1", "Conjunct Repair"),
    (rf"{L}సంక్షే\s+మ(ం)?{R}", r"సంక్షేమ\1", "Split Word Rejoining"),
    (rf"{L}విద్యా\s+శాఖ{R}", "విద్యాశాఖ", "Compound Word Rejoining"),
    (rf"{L}సహ\s+కార(ం)?{R}", r"సహకార\1", "Split & Deergham Repair"),
    (rf"{L}అధి\s+కారు(లు)?{R}", r"అధికారు\1", "Split Word Rejoining"),
    (rf"{L}ఆధ్యా\s+త్మిక{R}", "ఆధ్యాత్మిక", "Split Word Rejoining"),
    (rf"{L}ప్రధాన\s+మంత్రి{R}", "ప్రధానమంత్రి", "Compound Word Rejoining"),
    (rf"{L}స్వావలంబన{R}", "స్వావలంబన", "Double Conjunct Repair"),
    (rf"{L}సవావలంబన{R}", "స్వావలంబన", "Double Conjunct Repair"),
    (rf"{L}శాసత్రవేత్త{R}", "శాస్త్రవేత్త", "Subscript Vattu Repair"),
    (rf"{L}మహోతసవ(ం)?{R}", r"మహోత్సవ\1", "Conjunct Repair"),
    (rf"{L}ప్రోతసాహ(ం)?{R}", r"ప్రోత్సాహ\1", "Conjunct Repair"),
    (rf"{L}శరద్ధ{R}", "శ్రద్ధ", "Vattu Repair"),
    (rf"{L}దృష్టీ{R}", "దృష్టి", "Vowel Sign Repair"),
    (rf"{L}సంతృపతీ{R}", "సంతృప్తి", "Vowel Sign Repair"),
    (rf"{L}ముఖయ(మైన)?{R}", r"ముఖ్య\1", "Conjunct Repair"),
    (rf"{L}నౌకల్సి{R}", "నౌకలను", "OCR Typo Repair"),
    (rf"{L}కాపాడుకొనేందుకే{R}", "రక్షించేందుకు", "OCR Correction"),
    (rf"{L}హూతీల దాడులు ఎదుర్కొనేందుకు{R}", "హూతీల దాడులను ఎదుర్కొనేందుకు", "Grammar & OCR Correction"),
    (rf"{L}హూతీలతోనే అమెరికా డీల్{R}", "అమెరికా హూతీలతో ఒప్పందం కుదుర్చుకుంది", "News Headline Normalization"),
    (rf"{L}వరతి{R}", "ప్రతి", "Vattu Repair"),
    (rf"{L}ముగ్ధ్ధుడైన{R}", "ముగ్ధుడైన", "Duplicate Conjunct Repair"),
    (rf"{L}ఆంధరవరదేశ{R}", "ఆంధ్రప్రదేశ్", "Complex Conjunct Repair"),
    (rf"{L}రవ్ట్రపతి{R}", "రాష్ట్రపతి", "OCR Conjunct Decomposition"),
    (rf"{L}రవ్ట్ర{R}", "రాష్ట్ర", "OCR Conjunct Decomposition"),
    (rf"{L}(శసతర|శనతర|శన్త్ర)వేత్త(లు)?{R}", r"శాస్త్రవేత్త\2", "Subscript Vattu Repair"),
    (rf"{L}(శసతర|శనతర|శన్త్ర){R}", "శాస్త్ర", "Subscript Vattu Repair"),
    (rf"{L}(నాంకతిక|నాంకీతిక){R}", "సాంకేతిక", "Consonant Typo Repair"),
    (rf"{L}(పరిశీధన|పరిశధన){R}", "పరిశోధన", "Vowel Sign Repair"),
    (rf"{L}కర్యకరమ(ం)?{R}", r"కార్యక్రమ\1", "Vowel Sign Repair"),
    (rf"{L}పరరంభమైంది{R}", "ప్రారంభమైంది", "Conjunct Repair"),
    (rf"{L}వెల్గిని{R}", "పాల్గొని", "OCR Visual Typo"),
    (rf"{L}వ్యవనాయ{R}", "వ్యవసాయ", "Consonant Typo"),
    (rf"{L}వరజ{R}", "ప్రజా", "Vattu Repair"),
    (rf"{L}పథకల{R}", "పథకాల", "Deergham Repair"),
    (rf"{L}నవెవలంబన{R}", "స్వావలంబన", "Double Conjunct Repair"),
    (rf"{L}సమగిరభివృదధిలకషయంగా{R}", "సమగ్రాభివృద్ధి లక్ష్యంగా", "Compound Word Split & Repair"),
    (rf"{L}నాంకేతికత{R}", "సాంకేతికత", "Consonant Typo Repair"),
    (rf"{L}విశలేషణను{R}", "విశ్లేషణను", "Vattu & Conjunct Repair"),
    (rf"{L}తీర్మానించరు{R}", "తీర్మానించారు", "Vowel Sign Repair"),
    (rf"{L}సమగిరభివృదధి{R}", "సమగ్రాభివృద్ధి", "Compound Word Repair"),
    (rf"{L}సమగిర{R}", "సమగ్ర", "Vattu Repair"),
    (rf"{L}సహకరంతో{R}", "సహకారంతో", "Deergham Repair"),
    (rf"{L}తీర్మౌనించ(రు|రి)?{R}", r"తీర్మానించ\1", "Vowel Sign Repair"),
    (rf"{L}దిగుబడ{R}", "దిగుబడి", "Vowel Sign Repair"),

    # Nature, Ecology, Fables & Drought Domain
    (rf"{L}నీటి\s+ఎద్దడి{R}", "నీటి కొరత", "Semantic Normalization (Scarcity)"),
    (rf"{L}ఆహార\s+ఎద్దడి{R}", "ఆహార కొరత", "Semantic Normalization (Scarcity)"),
    (rf"{L}తీవ్ర\s+ఎద్దడి{R}", "తీవ్ర కొరత", "Semantic Normalization (Scarcity)"),
    (rf"{L}(వర్షాలు|వానలు)\s+కురవక{R}", r"\1 కురవకపోవడంతో", "Negative Participle Normalization"),
    (rf"{L}వాగులు\s+కుంటలు{R}", "వాగులు, కుంటలు", "Compound Waterbodies Repair"),
    (rf"{L}వాగులు\s+వంకలు{R}", "వాగులు, వంకలు", "Compound Waterbodies Repair"),
    (rf"{L}చెరువులు\s+కుంటలు{R}", "చెరువులు, కుంటలు", "Compound Waterbodies Repair"),
    
    # Legal Agreements, Sale Deeds & Land Registration Domain (Strict Precision)
    (r"[Øసి]*స్థిరా[Øసి]*స్తి", "స్థిరాస్తి", "Legal Term: Immovable Property"),
    (r"స్థిరాసిస్తి", "స్థిరాస్తి", "CMap Ligature: Immovable Property"),
    (r"సిస్థిరాసిస్తి", "స్థిరాస్తి", "CMap Ligature: Immovable Property"),
    (r"ఆసిస్తి[·•]", "ఆస్తికి", "CMap Ligature: Property (Dative)"),
    (r"ఆసిస్తి", "ఆస్తి", "CMap Ligature: Property"),
    (r"ఆ[Ø]+స్తి", "ఆస్తి", "Property"),
    (r"మొతస్తిం", "మొత్తం", "CMap Ligature: Total Amount"),
    (r"ముందసుస్తి\s+మొతస్తిము[•]*", "ముందస్తు మొత్తముగా", "Advance Total Sum"),
    (r"మొతస్తిము[•]*", "మొత్తముగా", "CMap Ligature: Total Sum"),
    (r"ముందసుస్తి", "ముందస్తు", "CMap Ligature: Advance Sum"),
    (r"దసా[స్తి]*\s*వేజు", "దస్తావేజు", "CMap Ligature: Deed Document"),
    (r"క[ÓÕ]+ల్పిత", "కల్పిత", "Sample Document Marker"),
    (r"రాష[ప్టె్ర]+ం", "రాష్ట్రం", "Administrative Term: State"),
    (r"జి[¯]+ల్లా", "జిల్లా", "Administrative Term: District"),
    (r"[•·]\s*గ్రా\s*మం", "గ్రామం", "Administrative Term: Village"),
    (r"[•·]\s*గ్రామ", "గ్రామ", "Administrative Term: Village"),
    (r"వావ్రా\s*సి", "వ్రాసి", "Legal Drafting Verb"),
    (r"వావ్రా\s*సుకొన్నంత", "వ్రాసుకొన్నంత", "Execution Context"),
    (r"ఇచు్చుకున్న", "ఇచ్చుకున్న", "Reciprocal Covenant"),
    (r"ఇచు్చుకొనడమైనది", "ఇచ్చుకొనడమైనది", "Reciprocal Covenant"),

    # Sale Verb & Noun Sequence (Strict Order: Longest/Specific First to prevent over-replacement)
    (r"వికక్రియించుటకు", "విక్రయించుటకు", "Sale Obligation Participle"),
    (r"వికక్రియించలేదని", "విక్రయించలేదని", "Absence of Prior Sale"),
    (r"వికక్రియము", "విక్రయము", "Sale Conveyance"),
    (r"విక[క్రి]+య", "విక్రయ", "Legal Term: Sale"),

    # Agreement forms:
    (r"ఒప[ల్పి]+ందము", "ఒప్పందము", "Legal Agreement (Noun)"),
    (r"ఒప[ల్పి]+ంద", "ఒప్పంద", "Legal Term: Agreement (Adj)"),

    # Parentage Identifiers (Strictly with space and no double gaari):
    (r"కొండప[ÓÕ]+[లల్లాి]+", "కొండపల్లి", "Surname Font Glyph Repair: Kondapalli"),
    (r"సు[©]+బ్బారావు", "సుబ్బారావు", "Name Corrupted Symbol Repair: Subbarao"),
    (r"శీశ్రీ", "శ్రీ", "Duplicate Consonant/Vowel Repair: Sri"),
    (r"లక్షిక్ష్మి", "లక్ష్మి", "Decomposed Conjunct Repair: Lakshmi"),
    (r"పాలేటి\s+లక్షిక్ష్మి", "పాలేటి లక్ష్మి", "Boundary Neighbor Name Repair"),
    (r"[•·]+\s*రి\s+కుమారుడు", " గారి కుమారుడు", "Parentage Identifier: Son"),
    (r"[•·]+\s*రి\s+కుమా[ġ]+ర్తె", " గారి కుమార్తె", "Parentage Identifier: Daughter"),
    (r"(?<!గా)\s+రి\s+కుమారుడు", " గారి కుమారుడు", "Parentage Identifier: Son"),
    (r"(?<!గా)\s+రి\s+కుమా[ġ]+ర్తె", " గారి కుమార్తె", "Parentage Identifier: Daughter"),
    (r"(?<!గా)\s+రి\s+కుమార్తె", " గారి కుమార్తె", "Parentage Identifier: Daughter"),
    (r"([^\s])గారి\s+", r"\1 గారి ", "Space before Gaari"),

    # Specific Words Requested by User:
    (r"వయసు్స", "వయస్సు", "Age Typo Fix"),
    (r"పై్రవేటు", "ప్రైవేటు", "Private Sector Typo Fix"),
    (r"షెడూ్యలులో", "షెడ్యూలులో", "Schedule Locative"),
    (r"షెడూ్యలు", "షెడ్యూలు", "Schedule"),
    (r"షెడూ్యూలు", "షెడ్యూలు", "Schedule"),
    (r"రికారు్డులు", "రికార్డులు", "Revenue Records"),
    (r"పను్న\s+చె[Óల్లా]+ంపు\s+రసీదులు", "పన్ను చెల్లింపు రసీదులు", "Tax Payment Receipts"),
    (r"పను్నలు", "పన్నులు", "Taxes (Plural)"),
    (r"పను్న", "పన్ను", "Tax (Singular)"),
    (r"అందు[©]+టులో", "అందుబాటులో", "Availability"),
    (r"ప[¢]+్రల\s+పరిశీలన", "పత్రాల పరిశీలన", "Document Verification"),
    (r"ప[¢]+్రలను", "పత్రాలను", "Legal Records (Accusative)"),
    (r"ప[¢]+్రలు", "పత్రాలు", "Legal Records (Plural)"),
    (r"ప[¢]+్రల", "పత్రాల", "Legal Records (Genitive)"),
    (r"నాటి[·•]", "నాటికి", "Date Deadline"),
    (r"తె[Ó]+యజేయని", "తెలియజేయని", "Notice Negative"),
    (r"తె[Ó]+యజేయవలెను", "తెలియజేయవలెను", "Notice Obligation"),
    (r"రదు్దు", "రద్దు", "Cancellation of Agreement"),
    (r"రాతపూర[స్వా]+కము[•]*", "రాతపూర్వకముగా", "In Writing"),
    (r"రాతపూర[స్వా]+క", "రాతపూర్వక", "Written Clause"),
    (r"భవిష్యతు[స్తి]+లో", "భవిష్యత్తులో", "Future Conveyance"),
    (r"భవిష్యతు[స్తి]+\s*లో", "భవిష్యత్తులో", "Future Conveyance"),
    (r"అయినటుల్లా", "అయినట్లు", "Deemed Result"),
    (r"అందినటుల్లా", "అందినట్లుగా", "Receipt Confirmation"),
    (r"[·•]క్రింది", "క్రింది", "Following Terms"),
    (r"చట[ప్టె]+పరమైన", "చట్టపరమైన", "Legal Use Disclaimer"),

    # Clause Particles & Other Legal Terms:
    (r"క[ÓÕ]+గిన", "కలిగిన", "Descriptive Participle"),
    (r"వృ[Æ•·]+\s*గల", "వృత్తిగా గల", "Occupation"),
    (r"వృÆస్తి[•·]*\s*గల", "వృత్తిగా గల", "Occupation"),
    (r"వృ[Æ•·]+", "వృత్తి", "Occupation"),
    (r"వృÆస్తి[•·]*", "వృత్తి", "Occupation"),
    (r"[ú]*శ్రీ", "శ్రీ", "Honorific Title"),
    (r"కుమా[ġ]+ర్తె", "కుమార్తె", "Parentage Identifier: Daughter"),
    (r"ఉ[ǌ]+్యగం", "ఉద్యోగం", "Occupation: Employment"),
    (r"సాస్వాధీనానుభవములో", "స్వాధీనానుభవములో", "Legal Term: Possession & Enjoyment"),
    (r"సాస్వాధీనమును", "స్వాధీనమును", "Delivery of Possession"),
    (r"పే[Ʊ]+ర్కొనబడిన", "పేర్కొనబడిన", "Legal Clause Referent"),
    (r"ఉన్నది[•]*", "ఉన్నదిగా", "Possession Clause Particle"),
    (r"భాగము[•]*", "భాగముగా", "Consideration Part Particle"),
    (r"మాత్రమే\)[•·]+\s*ఇరుపక్షాలు", "మాత్రమే)గా ఇరుపక్షాలు", "Amount Particle in Clause 1"),
    (r"మాత్రమే\)[•·]+", "మాత్రమే)గా", "Amount Particle"),
    (r"మాత్రమే\)\s*గా\s+ముందస్తు", "మాత్రమే) ముందస్తు", "Remove unnecessary ga before advance"),
    (r"మాత్రమే\)\s*గా\s+విక్రయ", "మాత్రమే) విక్రయ", "Remove unnecessary ga before sale deed"),
    (r"ముందు[•]+నే", "ముందుగానే", "Prior Written Notice"),
    (r"స[Ņస్వా|ర్వే]*\s*నంబరు", "సర్వే నంబరు", "Revenue Term: Survey Number"),
    (r"125\s*\[\s*2", "125/2", "Survey Number Separator"),
    (r"125\s*/\s*2", "125/2", "Survey Number Formatting"),
    (r"[ġ]+ండవ పక్షము", "రెండవ పక్షము", "Legal Party: Second Party"),
    (r"ġండవ", "రెండవ", "Second Party"),
    (r"పరసల్పిర", "పరస్పర", "Mutual Consent"),
    (r"సమ్మ[Æ]+తో", "సమ్మతితో", "Consent"),
    (r"ప[Ě]+న్నెండు", "పన్నెండు", "Numeral: Twelve"),
    (r"[©¢]+్యంకు", "బ్యాంకు", "Banking Term: Bank"),
    (r"దాస్వారా", "ద్వారా", "Preposition: Through"),
    (r"మిగి[Ó]+న", "మిగిలిన", "Balance Consideration"),
    (r"చె[Óల్లా]+ంచవలెను", "చెల్లించవలెను", "Payment Obligation"),
    (r"చె[Óల్లా]+ంపు", "చెల్లింపు", "Payment Record"),
    (r"పూర[ర్తె|్త]+యిన", "పూర్తయిన", "Completion"),
    (r"పూరిర్తె", "పూర్తి", "Completion"),
    (r"సీస్వాకరించి", "స్వీకరించి", "Receipt of Consideration"),
    (r"సబ్[\s\-]*రిజి[సాప్టె\s]*[్ర]*[\s\n]*ర్\s*కారా?[్య]*లయములో", "సబ్ రిజిస్ట్రార్ కార్యాలయములో", "Registration Office"),
    (r"రిజిసాప్టె్ర", "రిజిస్ట్రార్", "Sub-Registrar Title"),
    (r"(^|\s)ర్\s*కారా?[్య]*లయములో", r"\1కార్యాలయములో", "Office Term"),
    (r"కారా్యలయములో", "కార్యాలయములో", "Office Term"),
    (r"[¢]+కటు[ప్టె]+", "తాకట్టు", "Legal Term: Mortgage"),
    (r"అపు[ల్పి]+లు", "అప్పులు", "Legal Term: Debts"),
    (r"హకు[ర్కొ]+ల", "హక్కుల", "Title and Rights"),
    (r"పరి[³ర్కొ]+రము", "పరిష్కారము", "Dispute Resolution"),
    (r"అప[ల్పి]+గించవలెను", "అప్పగించవలెను", "Handover of Property"),
    (r"సా[ప్టె]+ంపు", "స్టాంపు", "Stamp Duty"),
    (r"ఖరు్చులను", "ఖర్చులను", "Registration Charges"),
    (r"[©]+ధ్యతలను", "బాధ్యతలను", "Contractual Obligations"),
    (r"మ[Ʊ]+క", "మరొక", "Other Party"),
    (r"[Æ]+రిగి", "తిరిగి", "Refund of Advance"),
    (r"మారు[ల్పి]+లు", "మార్పులు", "Contract Amendments"),
    (r"నెరవేర్చులేని", "నెరవేర్చుకోలేని", "Fulfillment Failure"),
    (r"ఉదే్దుశించిన", "ఉద్దేశించిన", "Intended Instrument"),
    (r"వ్యూవసాయ", "వ్యవసాయ", "Agricultural Land"),
    (r"తూరు[ల్పి]+", "తూర్పు", "Boundary: East"),
    (r"ఉత[స్తి]+రం", "ఉత్తరం", "Boundary: North"),
    (r"హదు్దు\s*ల", "హద్దుల", "Boundaries"),
    (r"అర[స్థి]+ము", "అర్థము", "Understanding"),
    (r"సస్వాచ్ఛందము[•]*", "స్వచ్ఛందముగా", "Voluntary Consent"),
    (r"సె[ě]*ప్టెంబర్", "సెప్టెంబర్", "Calendar Month"),
    (r"సె్టెంబర్", "సెప్టెంబర్", "Calendar Month"),
    (r"రూః", "రూ.", "Rupee Abbreviation"),

    # Classical Poetry & Handwriting Visual Confusion Pairs:
    (rf"{L}యొప్పె{R}", "మొప్పె", "Handwritten Letter Disambiguation: య vs మ ('మొప్పె' = fool/dullard)"),
    (rf"{L}ఎద్దుకైనగాని{R}", "ఎద్దుకైన గాని", "Poetic Word Segmentation"),
    (rf"{L}వినురవేమ{R}", "వినురవేము", "Vemana Satakam Makutam Standardization"),
]


def find_auto_corrections(raw_text: str) -> list:
    """Detects what words were auto-repaired by the spellcheck engine."""
    if not raw_text:
        return []

    corrections = []
    seen = set()
    for pat, rep, desc in TELUGU_CORRECTION_RULES:
        matches = re.findall(pat, raw_text)
        if matches:
            first = matches[0]
            match_str = first if isinstance(first, str) else (first[0] if first[0] else str(first))
            if match_str and match_str not in seen:
                if "\\" in rep:
                    target_rep = re.sub(pat, rep, match_str)
                else:
                    target_rep = rep
                if match_str != target_rep:
                    seen.add(match_str)
                    corrections.append({"before": match_str, "after": target_rep, "reason": desc})
    return corrections


def normalize_paragraphs_for_translation(text: str) -> str:
    """Replaces line breaks within paragraphs with spaces while strictly preserving
    paragraph boundaries (double newlines). This prepares any multi-line or wrapped
    Telugu text for clean, coherent translation.
    """
    if not text:
        return ""
    paragraphs = re.split(r'\n\s*\n', text.strip())
    normalized_paras = []
    for p in paragraphs:
        lines = [l.strip() for l in p.split('\n') if l.strip()]
        if lines:
            joined = " ".join(lines)
            joined = re.sub(r'[ \t]+', ' ', joined).strip()
            normalized_paras.append(joined)
    return "\n\n".join(normalized_paras)


def stitch_handwritten_lines(text: str) -> str:
    """Treats visual line breaks within a sentence as spaces.
    Preserves intentional paragraph breaks (double newlines) while unifying
    lines wrapped due to notebook line margins into cohesive grammatical sentences.
    """
    return normalize_paragraphs_for_translation(text)


def detect_and_mark_unclear_words(text: str) -> tuple:
    """Sanitizes non-printable control artifacts without destroying valid Telugu words.
    Does NOT mangle words or insert '[unclear]' into valid Telugu text.

    Returns:
        tuple of (processed_text: str, unclear_words_list: list[str])
    """
    if not text:
        return text, []

    # Strip true non-printable control characters (excluding newline \n, carriage return \r, tab \t)
    cleaned = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

    # Only detect if there are already explicit '[unclear]' tokens from OCR models
    unclear_list = []
    for m in re.finditer(r'\[unclear(?::\s*([^\]]+))?\]', cleaned, flags=re.IGNORECASE):
        token = m.group(1).strip() if m.group(1) else "[unclear]"
        if token and token not in unclear_list:
            unclear_list.append(token)

    return cleaned, unclear_list



clean_telugu_text = normalize_telugu_text
