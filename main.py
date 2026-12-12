import re
def codonChart(wordList):
    if len(wordList) > 3:
        return "CODON ERROR"
    if wordList[0] == "A":
        if wordList[1] == "G":
            if wordList[2] in ("A", "G"):
                return "Arginine"
            if wordList[2] in ("C", "U"):
                return "Serine"
        if wordList[1] == "A":
            if wordList[2] in ("A", "G"):
                return "Lysine"
            if wordList[2] in ("C", "U"):
                return "Asparagine"
        if wordList[1] == "C":
            return "Threonine"
        if wordList[1] == "U":
            if wordList[2] == "G":
                return "Methionine"
            else:
                return "Isoleucine"
    elif wordList[0] == "C":
        if wordList[1] == "G":
            return "Arginine"
        if wordList[1] == "A":
            if wordList[2] in ("G", "A"):
                return "Glutamine"
            if wordList[2] in ("C", "U"):
                return "Histidine"
        if wordList[1] == "C":
            return "Proline"
        if wordList[1] == "U":
            return "Leucine"
    elif wordList[0] == "U":
        if wordList[1] == "G":
            if wordList[2] == "A":
                return "STOP"
            if wordList[2] == "G":
                return "Tryptophan"
            if wordList[2] in ("C", "U"):
                return "Cysteine"
        if wordList[1] == "A":
            if wordList[2] in ("A", "G"):
                return "STOP"
            if wordList[2] in ("U", "C"):
                return "Tyrosine"
        if wordList[1] == "C":
            return "Serine"
        if wordList[1] == "U":
            if wordList[2] in ("A", "G"):
                return "Leucine"
            if wordList[2] in ("U", "C"):
                return "Phenylalanine"
    elif wordList[0] == "G":
        if wordList[1] == "G":
            return "Glycine"
        if wordList[1] == "A":
            if wordList[2] in ("G", "A"):
                return "Glutamic Acid"
            if wordList[2] in ("U", "C"):
                return "Aspartic Acid"
        if wordList[1] == "C":
            return "Alanine"
        if wordList[1] == "U":
            return "Valine"
    return ("CODON ERROR")
def TemplateToRNA(template):
    chars = list(template)
    for i in range(0, len(chars)):
        if chars[i] == "G":
            chars[i] = "C"
        elif chars[i] == "C":
            chars[i] = "G"
        elif chars[i] == "A":
            chars[i] = "U"
        elif chars[i] == "T":
            chars[i] = "A"
    return "".join(chars)
def codingToRNA(coding):
    return coding.replace("T", "U")
def DnaToProteins(DNA, template, offset=0):
    result = []
    if template:
        Template = TemplateToRNA(DNA)
    else:
        Template = codingToRNA(DNA)
    result += [Template]
    result += [[],[]]
    for i in range(offset, len(Template), 3):
        codon = Template[i:i + 3]
        result[1] += [codon]
        if len(codon) < 3:
            break
        aminoAcid = codonChart(codon)
        result[2] += [aminoAcid]
    return result
def processInput(inputStr):
    return re.sub(r'[^ATCG]', '', inputStr.upper())

data = DnaToProteins(processInput(input("Enter DNA sequence: ")), True if input("Use template? (y/n): ").lower() == "y" else False, offset=int(input("Enter offset (0 for none): ")))
print(" ".join(data[1]))
print(" ".join(data[2]))

