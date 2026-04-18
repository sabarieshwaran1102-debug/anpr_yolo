STATE_MAPPING = {
    "AP":"Andhra Pradesh","AR":"Arunachal Pradesh","AS":"Assam","BR":"Bihar",
    "CG":"Chhattisgarh","GA":"Goa","GJ":"Gujarat","HR":"Haryana",
    "HP":"Himachal Pradesh","JH":"Jharkhand","KA":"Karnataka","KL":"Kerala",
    "MP":"Madhya Pradesh","MH":"Maharashtra","MN":"Manipur","ML":"Meghalaya",
    "MZ":"Mizoram","NL":"Nagaland","OD":"Odisha","PB":"Punjab","RJ":"Rajasthan",
    "SK":"Sikkim","TN":"Tamil Nadu","TG":"Telangana","TS":"Telangana",
    "TR":"Tripura","UP":"Uttar Pradesh","UK":"Uttarakhand","WB":"West Bengal",
    "DL":"Delhi","CH":"Chandigarh","PY":"Puducherry","JK":"Jammu & Kashmir",
    "LA":"Ladakh","AN":"Andaman and Nicobar","DD":"Daman and Diu",
    "DH":"Dadra and Nagar Haveli","LD":"Lakshadweep","BH":"Bihar (Special)"
}

RTO_MAPPING = {
    # Full Tamil Nadu RTO database:
    "TN01":"Chennai Central (Ayanavaram)","TN02":"Chennai North West (Anna Nagar)",
    "TN03":"Chennai North East (Tondiarpet)","TN04":"Chennai East (Royapuram)",
    "TN05":"Chennai North (Kolathur)","TN06":"Chennai South East (Mandavelli)",
    "TN07":"Chennai South (Adyar)","TN09":"Chennai West (K. K. Nagar)",
    "TN10":"Chennai South West (Virugambakkam)","TN11":"Tambaram",
    "TN12":"Poonamallee","TN13":"Ambattur","TN14":"Sholinganallur",
    "TN15":"Ulundurpet","TN15M":"Kallakurichi","TN16":"Tindivanam",
    "TN16Z":"Gingee","TN18":"Red Hills","TN18Y":"Gummidipoondi",
    "TN19":"Chengalpattu","TN19Y":"Thirukazhugundram","TN19Z":"Madurantakam",
    "TN20":"Tiruvallur","TN20X":"Thiruthani","TN21":"Kanchipuram",
    "TN22":"Meenambakkam","TN23":"Vellore","TN23T":"Gudiyatham",
    "TN24":"Krishnagiri","TN25":"Thiruvannamalai","TN27":"Salem",
    "TN28":"Namakkal (North)","TN28Z":"Rasipuram","TN29":"Dharmapuri",
    "TN29W":"Palacode","TN29Z":"Harur","TN30":"Salem (West)","TN30W":"Omalur",
    "TN31":"Cuddalore","TN31Y":"Neyveli","TN31Z":"Panruti","TN32":"Villupuram",
    "TN33":"Erode (East)","TN34":"Tiruchengode","TN34M":"Kumarapalayam",
    "TN36":"Gobichettipalayam","TN36W":"Bhavani","TN36Z":"Sathyamangalam",
    "TN37":"Coimbatore (South)","TN37Z":"Sulur","TN38":"Coimbatore (North)",
    "TN39":"Tirupur (North)","TN39Z":"Avinashi","TN40":"Mettupalayam",
    "TN41":"Pollachi","TN41W":"Valparai","TN42":"Tirupur (South)",
    "TN42Y":"Kangayam","TN43":"Ooty","TN43Z":"Gudalur",
    "TN45":"Tiruchirapalli (West)","TN45Z":"Manapparai","TN46":"Perambalur",
    "TN47":"Karur","TN47X":"Manmangalam","TN47Y":"Aravakurichi",
    "TN47Z":"Kulithalai","TN48":"Srirangam","TN48X":"Lalgudi",
    "TN48Y":"Musiri","TN48Z":"Thuraiyur","TN49":"Thanjavur",
    "TN49Y":"Pattukottai","TN50":"Tiruvarur","TN50Y":"Thiruthuraipoondi",
    "TN50Z":"Mannargudi","TN51":"Nagapattinam","TN52":"Sankagiri",
    "TN54":"Salem (East)","TN55":"Pudukottai","TN55Y":"Iluppur",
    "TN55Z":"Aranthangi","TN56":"Perundurai","TN57":"Dindigul",
    "TN58":"Madurai (South)","TN58Y":"Usilampatti","TN58Z":"Thirumangalam",
    "TN59":"Madurai (North)","TN59V":"Vadipatti","TN59Z":"Melur",
    "TN60":"Theni","TN60Z":"Uthamapalayam","TN61":"Ariyalur",
    "TN63":"Sivaganga","TN63Z":"Karaikudi","TN64":"Madurai (Central)",
    "TN65":"Ramanathapuram","TN65Z":"Paramakudi","TN66":"Coimbatore (Central)",
    "TN67":"Virudhunagar","TN67W":"Aruppukottai","TN68":"Kumbakonam",
    "TN69":"Thoothukudi","TN70":"Hosur","TN72":"Tirunelveli",
    "TN72V":"Valliyur","TN73":"Ranipet","TN73Z":"Arakkonam",
    "TN74":"Nagercoil","TN75":"Marthandam","TN76":"Tenkasi",
    "TN76Y":"Ambasamudram","TN77":"Attur","TN77Z":"Vazhapadi",
    "TN78":"Dharapuram","TN78M":"Udumalpet","TN79":"Sankarankovil",
    "TN81":"Tiruchirapalli (East)","TN81Z":"Thiruverumbur",
    "TN82":"Mayiladuthurai","TN82Z":"Sirkazhi","TN83":"Vaniyambadi",
    "TN83M":"Thirupattur","TN83Y":"Ambur","TN84":"Srivilliputhur",
    "TN84U":"Rajapalayam","TN85":"Kundrathur","TN86":"Erode (West)",
    "TN87":"Sriperumbudur","TN88":"Namakkal (South)","TN88Z":"Paramathi Velur",
    "TN90":"Salem (South)","TN91":"Chidambaram","TN91Z":"Virudhachalam",
    "TN92":"Thiruchendur","TN93":"Mettur","TN94":"Palani",
    "TN94Z":"Oddanchatram","TN95":"Sivakasi","TN96":"Kovilpatti",
    "TN97":"Arani","TN97Z":"Cheyyar","TN99":"Coimbatore (West)",
    # Other states - basic RTOs:
    "KL01":"Thiruvananthapuram","KL02":"Kollam","KL07":"Ernakulam",
    "KA01":"Bangalore Central","KA41":"Mysuru","MH01":"Mumbai (South)",
    "DL01":"New Delhi","AP01":"Srikakulam","GJ01":"Ahmedabad",
    "UP01":"Lucknow","WB01":"Kolkata (North)","TG01":"Hyderabad (West)"
}

def get_district(plate_number: str) -> str:
    import re
    if not plate_number or len(plate_number) < 4:
        return "Unknown"
    plate = plate_number.upper()
    match = re.match(r'^([A-Z]{2})(\d{2,3})([A-Z]{1,2})(\d{4})$', plate)
    if not match:
        return "Unknown"
    state_code = match.group(1)
    rto_num = match.group(2)
    series = match.group(3)
    base_key = f"{state_code}{rto_num}"
    extended_key = f"{base_key}{series}"
    if extended_key in RTO_MAPPING:
        return RTO_MAPPING[extended_key]
    if base_key in RTO_MAPPING:
        return RTO_MAPPING[base_key]
    return "Unknown"

def get_state(plate_number: str) -> str:
    if not plate_number or len(plate_number) < 2:
        return "Unknown"
    return STATE_MAPPING.get(plate_number[:2].upper(), "Unknown")
