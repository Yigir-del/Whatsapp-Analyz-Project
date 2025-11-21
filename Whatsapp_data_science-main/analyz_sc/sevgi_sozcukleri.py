# Sadece tek kelimelikleri al ve tekrarları sil
kelimeler = [
    # Temel sevgi sözcükleri ve varyasyonları
    "seviyorum", "seviyorun", "seviorum", "seviyurum", "sevyorum", "sevi", "sev",
    "aşkım", "askım", "askm", "aşkim", "aşqım", "askiim", "aşkiim",
    "canım", "canim", "canm", "caniim", "caanum", "caan",
    "hayatım", "hayatim", "hayatm", "hayaatım", "hyatm", "hyat",
    "bebeğim", "bebegim", "bebem", "bebeeim", "bbm", "bebee",
    "tatlım", "tatlim", "tatlm", "tatliim", "tatluum", "tatli",
    "güzelim", "guzelim", "guzel", "güzel", "guzell", "güzell",
    
    # Aile sevgisi
    "annecim", "anneciim", "anacim",
    "babacım", "bbm", "babaciim",
    "kardeşim", "kardesim", "krdş",
    "ablacım", "ablaciim", "ablee", "abl",
    "abicim", "abiicim", "abiim", "ab",
    "dedecim", "dedeciim", "deed", "dd",
    "ninecim", "nineciim", "nne", "nn",
    
    # Romantik sevgi sözcükleri
    "aşk", "ask", "aşşk", "aşkk", "assk", "aaşk",
    "sevgi", "sevgii", "sevgili", "sevgilim", "sevglm", "svg",
    "kalp", "kalbi", "kalbim", "klp", "kalpp", "kalib",
    "ruh", "ruhu", "ruhum", "ruhumm", "rhm", "rh",
    "gönül", "gonul", "gönlüm", "gonlum", "gnl", "gönüll",
    "nefes", "nefesim", "nfs", "nefees", "neffes",
    "öpücük", "opucuk", "öpücüğüm", "opucugum", "öp", "op",
    "sarılmak", "sarilmak", "sarıl", "saril", "sar", "sarılma",
    
    # Övgü ve takdir
    "mükemmel", "mukemmel", "mükeml", "mukemell", "mkml", "mükemmell",
    "harika", "hariika", "harikaa", "hrka", "harik", "harikasın",
    "muhteşem", "muhtesem", "muhteşeem", "mhtşm", "muhts", "muhteseem",
    "süper", "super", "süperr", "süpeeer", "spr", "süp",
    "enfes", "enfeess", "enfees", "enfs", "enfessin", "enf",
    "efsane", "efsanee", "efsaane", "efsn", "efsannesin", "efs",
    "perfect", "perfekt", "prfct", "perfct", "perf", "mükemmel",
    "amazing", "amazingg", "amzing", "amazng", "amz", "şahane",
    "gorgeous", "gorgeouss", "grgeous", "gorgeus", "gor", "çok güzel",
    "beautiful", "beautifull", "beautful", "beutiful", "btfl", "güzel",
    
    # Şefkat ve ilgi
    "canısı", "canisi", "canis", "canıs", "caniisi", "caans",
    "papatya", "papatyam", "papatyacım", "papatya", "ppaty", "papatya",
    "çiçek", "cicek", "çiçeğim", "cicegim", "çiçeekk", "çiçekk",
    "melekçik", "melekçik", "melekcik", "mlk", "melekk", "melek",
    "prenses", "prensees", "prensesim", "prns", "prensees", "prensees",
    "sultan", "sultaan", "sultanım", "sultaniim", "slt", "sultaan",
    "kraliçe", "kralice", "kraliçem", "kralicem", "kraliç", "kralice",
    "şeker", "seker", "şekerim", "sekerim", "şek", "şekerr",
    "bal", "ballım", "balim", "baal", "baaal", "balll",
    
    # Mutluluk ifadeleri
    "mutlu", "mutluu", "mutluum", "mtl", "mutluyum", "muutlu",
    "keyif", "keyifli", "keyiff", "kyf", "keyifliyim", "keyf",
    "huzur", "huzurlu", "huzuurlu", "hzr", "huzurluyum", "huzuur",
    "neşe", "nese", "neşeli", "neseli", "nş", "neşeeli",
    "gülümseme", "gulumseme", "gülümse", "gulumse", "gülms", "güllümse",
    "kahkaha", "kahkaham", "khk", "kahkahaaa", "kahkahalar", "kahk",
    
    # Özel günler
    "doğum", "dogum", "doğumgünü", "dogumgunu", "dogum", "doğm",
    "yıldönümü", "yildonumu", "yıldönüm", "yildonum", "yldnm", "yıldönümüü",
    "hediye", "hediyee", "hdy", "hediyem", "hediyeciik", "hed",
    "sürpriz", "surpriz", "sürpriiz", "srpriz", "süpr", "sürpriizz",
    "kutlama", "kutlamaa", "kutluyorum", "kutluyoruum", "kutl", "kutlamalar",
    "tebrik", "tebrikler", "tbrk", "tebriik", "tebrikleer", "tbr",
    
    # İyi dilekler
    "sağlık", "saglik", "sağlıklı", "saglikli", "sağl", "saalık",
    "bereket", "berekt", "bereketli", "bereketlii", "brkt", "berekeet",
    "başarı", "basari", "başarılar", "basarilar", "başar", "bşr",
    "mutluluk", "mutluluuk", "mutluluklar", "mutluluklar", "mtllk", "mutluluğ",
    "huzur", "huzurlar", "huzuurlar", "hzrlar", "huzuurr", "hzr",
    "barış", "baris", "barışık", "barisik", "brş", "baariş",
    
    # Modern ifadeler
    "love", "luv", "lovee", "loveee", "loov", "loove",
    "heart", "heartt", "hearrtt", "hrt", "haart", "hearrrt",
    "babe", "baby", "babyy", "bby", "babee", "bayb",
    "honey", "hunny", "hun", "hony", "honeey", "hnn",
    "sweet", "sweett", "swet", "sweeet", "swt", "sweetie",
    "dear", "dearr", "deaar", "dr", "deaaar", "deeer",
    "kiss", "kisss", "kss", "kiiss", "kisses", "kişş",
    "hug", "hugg", "huggg", "hg", "hugss", "hugggs",
    
    # Emoji benzeri kelimeler
    "kalpli", "kalplii", "kalp", "kalpler", "klp", "kalppp",
    "öpücüklü", "opucuklu", "öpücüklüü", "opucukluuu", "öpücükss", "öpüş",
    "gülücük", "gulucuk", "gülücükk", "gulucukk", "gülc", "gülücüük",
    "winky", "wink", "göz", "gözü", "gözükırp", "gözkırp",
    
    # Türkçe internet slang
    "cnm", "aşkm", "bbm", "tatlm", "gzlm", "hyatm",
    "sevgim", "svgm", "svg", "svgrm", "aşkim", "aşkım",
    "balım", "blm", "bal", "ballm", "şekerim", "şkrm",
    "canim", "cnm", "can", "caan", "caanm", "canim",
    
    # Yeni nesil sevgi ifadeleri
    "crush", "crussh", "crsh", "cruush", "craash", "crssh",
    "vibes", "vibe", "viibee", "vbss", "vaibs", "vaybz",
    "mood", "moodd", "md", "muud", "moood", "mooodd",
    "queen", "king", "kween", "qeen", "queeen", "kng",
    "bestie", "besty", "bst", "bestii", "bestiee", "bstii",
    "soulmate", "soul", "ruheşi", "ruhikizi", "ruheşim", "ruheş",
    
    # Geleneksel Türkçe sevgi sözcükleri
    "gözümün", "gozumun", "gözm", "gözüm", "gozum", "gözümm",
    "nuru", "nuruu", "nurm", "nurum", "nuurum", "nrum",
    "güneşim", "gunesim", "güneş", "gunes", "güneşş", "güneşiim",
    "ayışığım", "ayisigim", "ay", "ayim", "ayışığı", "ayışığıım",
    "yıldızım", "yildizim", "yıldız", "yildiz", "yıldızz", "yıldıziim",
    "incim", "inciim", "inci", "incii", "inccim", "inciimm",
    "elmasım", "elmasim", "elmas", "elmaas", "elmasiim", "elmss",
    
    # Geleneksel hoşgörü
    "hoşgel", "hosgl", "hoşgeldin", "hosgeldin", "hoşgeeldin", "hş",
    "hoşbuldum", "hosbuldum", "hoşbulduk", "hosbulduk", "hşbldm", "hoşbul",
    "safa", "safaa", "safalar", "saffaa", "sfa", "safaalar",
    "merhaba", "mrb", "merhaba", "merhaaba", "mrhb", "merhabalar",
    
    # Övgü sıfatları
    "güzel", "guzel", "güzell", "guzell", "gzl", "güzelll",
    "tatlı", "tatli", "tatlii", "tatliiii", "ttl", "tatliii",
    "sevimli", "sevimli", "sevmlii", "sevimliiii", "svml", "sevimliı",
    "şirin", "sirin", "şiriin", "siriin", "şrn", "şirinn",
    "yakışıklı", "yakisikli", "yakışık", "yakisik", "ykşkl", "yakışıklıı"
]