
    
def normalise_postcode(raw: str) -> str | None:     
    #return raw.capitalize()  --> nr1 3ns -> Nr1 3ns
    # return raw.strip().upper()
    cleaned = raw.replace(" ", "").upper()        

    if not 5 <= len(cleaned) <= 7:
        return None
    
    outward = cleaned[:-3]
    inward = cleaned[-3:]
    # print (inward)
    # print (outward[0])
    
    if not (inward[0].isdigit() and inward[1:].isalpha()):
        return None
    
    if not (outward[0].isalpha() and outward.isalnum()):
        return None
    
    return outward + " " + inward
        
    
if __name__ == "__main__":
    print("nr1 3ns")
    print(normalise_postcode("SW1A1AA"))
    print(normalise_postcode(" nr1 3ns "))
    print(normalise_postcode("M13SJ"))
    print(normalise_postcode("1R1 3AB"))
        
    
