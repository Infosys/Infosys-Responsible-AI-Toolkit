"""
Common Hinglish words, meaning Hindi typed in Latin letters. Written by hand for this module.

These lists only say which words are ordinary, so that they are not taken for a name or a place.
"""

# Grammar words that decide whether a sentence is Hinglish. Words that English also has, such as "maine" (I)
# or "use" (him), are in COMMON_WORDS instead.
MARKER_WORDS = set("""
ka ki ke ko ne se mein mei hai hain he hoon hun hu tha thi hua hui kya kyun kyu kyon kab kahan kaha kaun
kaunsa konsa kaise kaisa kaisi kitna kitne kitni nahi nahin nhi nai aur ya lekin magar kyunki isliye agar toh
phir fir bhi mera mere mujhe muje mujhse mai hame humein hamara hamare hamari tum tumhara tumhare tumhari
tumhe aap aapka aapke aapki aapko aapne apka apke apki apko apna apne apni uska uske uski unka unke unki unhe
unhone unse usse iska iske iski ise inka inke inki isse yeh ye woh wo voh yahan wahan jab jisme jisse koi kuch
sab sabhi abhi kal aaj parso subah shaam raat dopahar wala wale wali liye liya karo kare karen karein karna
karne karke kardo kijiye kariye raha rahe rahi gaya gaye gayi chahiye chahta chahti sakta sakte sakti hoga
hogi honge hota hoti hote bahut bohot zyada thoda thodi achha acha accha theek thik haan ji bhai yaar didi pe
par tak sirf bas pehle baad paas saath batao bataiye bolo dena dedo dijiye bhejo meri ap
""".split())

# Marker words that are also ordinary English words or names. They never make a sentence Hinglish on their own,
# so "He called Leo" stays English.
WEAK_MARKER_WORDS = set("""
he par pe ya ye ne se ap tum mai hun tha
""".split())

# Verbs: every stem is combined with every ending, e.g. kar + na, ta, te, iye, enge. "-" is the bare stem.
VERB_STEMS = """
kar bata bol bhej dekh dikha de le la lag laga mil mila ja aa khol bana chal chala ruk rok pahunch pahuch
pohoch nikal nikaal samajh samjha sun suna padh padha likh likha pooch puch khareed kharid bech badal badl
hata jod bhar kat kaat kaam rakh rah reh baith uth utha so sulgha pee pi kha khila pilaa dila daal dal mang
maang maan bach bacha bhool bhul sakh seekh sikha chhod chod pakad gir gira jag jaga soch dhundh dhoond khoj
mit mita khel dho pehn pehan ghoom ghum bulaa bula lauta laut bhag bhaag tod phek fek chuk chahe hatt ubal
pakaa paka khatkhata chhupa chhup baja baj dohra jaan jan manga mangwa karwa karva bhijwa dilwa banwa chuka ho
rukwa jala bujha pad sambhal bigad bigda sudhar khinch kara karaa dilaa jaa laa banaa bajaa lagaa bataa dikhaa
dikh nikl pehen rahe chah bhejk
""".split()
VERB_ENDINGS = """
- a e i o na ne ni ta te ti ya ye yi iye iyega iyo kar ke unga ungi oonga ega egi enge engi oge ogi u un oon
en ein yen yein yin aon on unge aungi aunga ey eya
""".split()

# Other everyday Hindi words.
COMMON_WORDS = set("""
ek teen chaar paanch panch chhe saat aath nau das bees pachas sau hazaar hazar lakh karod dono teeno pehla
pehli doosra dusra dusre dusri aadha adha poora pura poore pure poori puri sara saara sare saare sari saari
har hafta hafte hafton haftey mahina mahine mahiney saal din dino dinon ghanta ghante ghantey ghanton minat
baje bajhe baj samay samaya waqt vaqt der jaldi dobara wapas vapas waapas phirse firse hamesha kabhi turant ab
tab tabhi jabse jabtak kabtak baar bar dafa agla agle agley agli pichhla pichhle pichhli pichla pichle pichli
naya naye nayi nae purana purane purani bada bade badi chhota chhote chhoti chota chote choti lamba lambi
lambe kam zada jyada bilkul shayad zaroor jarur zaroori zaruri zarurat jarurat zaroorat galat galti sahi saaf
kharab khrab bekar mushkil aasan asaan mehenga mehnga sasta garam garm garmi thand thanda thandi sardi mausam
mausum mousam barish baarish dhoop hawa toofan toofaan barf bijli paani pani khana khaana chai doodh roti
sabzi chawal ghar dukaan dukan daftar rasta raasta raste raaste sadak gaadi gadi shahar sheher gaon gaaon
jagah jagha kamra darwaza bazaar bazar naam nam pata number paisa paise paison rupaye rupaya rupay khata
khaata byaaj byaj kiraya kiraaya kharcha udhaar udhar karz karza hisaab hisab jama kist beema rashi vetan kaam
kaaj naukri nokri maalik log logon aadmi admi aurat ladka ladke ladki bachcha baccha bachche bacche bachchon
bacchon bachchi beta bete beti betiyan maa mata pita pitaji papa mummy behen bahan behan bhaiya chacha chachi
mama mami nana nani dada dadi pati patni dost doston padosi shaadi shadi janamdin tyohar chhutti chutti yatra
dard dawa dawai dawaai ilaj ilaaj bimar beemar bimari sar haath hath pair aankh aankhen khoon tabiyat swasthya
jawab javab sawaal sawal baat baatein baten batein shikayat madad sahayata suchna suchit sampark kripya
kripaya meherbani dhanyavaad dhanyavad shukriya namaste namaskar maaf maafi yaad yad khabar jaankari jankari
kagaz kagaj kaagaz dastavez avedan aavedan anurodh patra chitthi parcha saaman saman cheez cheeze cheezein
cheezen chiz chize kapde kapda kitab kitaab gaana gana gaane gane geet khel madhyam tarah tareeka tarika wajah
vajah karan matlab arth sthan hissa bheed shor awaaz awaz avaaz gussa dukh sukh pyaar pyar darr neend bhookh
pyaas zor zara jara idhar aage peeche piche upar uper neeche niche andar bahar baahar beech saamne samne aas
daayein baayein seedha sidha ulta alag sath bagair bina sivaay siwa alawa taki taaki warna varna balki yaani
yani jaise jaisa jaisi waisa vaisa waise vaise aisa aise aisi utna utne utni itna itne itni jitna jitne jitni
jis jise jiska jiske jiski jisko jin jinhe kis kise kisko kiska kiske kiski kisi kisne kin kinhe un unko us
usko usne in inko is isko isne ispe uspe usme isme unme mujhko tujhe tujhko tera tere teri tu tumne tumko
humne humko humse aapse apse khud swayam saheb sahab saab kaisey kaisay kesa kese kesi kidhar kyo kyoon na mat
haa han nahee achhe ache achhi achi acche acchi behtar sundar mazedaar khush dukhi pareshan khatam khatm shuru
shuruaat band chalu chaalu khula khuli khule bandh kho khoya darj gumm gum chori kharch sabse sabko sabka
sabke tayyar taiyar shamil shaamil lagbhag kareeb karib taraf kaafi kafi bohut bhot itminan parson tarikh
tareekh somwar somvaar mangalwar budhwar guruwar shukravar shaniwar raviwar itwaar ola bikri kharidari maal
desh videsh sarkar sarkari kanoon police thana adalat diya diye di do li lo dega degi denge doge dunga dungi
lunga lungi lenge loge gai jayega jaayega jayegi jaayegi jayenge jaunga jaungi jaaunga jaye jaaye jao jaao
jana jaana aaya aayi aaye aayega aayegi aayenge aunga aaunga aana ana aao aaiye aaja aajao aajana jaiye kiya
kiye kari rakhi rahega rahegi rahenge rahunga raho rahiye hona hone hogaya hogayi hojaye hojayega hojao thhi
thay padega padegi padta padti padhti padhta lijiye lijiyega dijiyega kijiyega kahiye kaho kehna kehte kehta
kehti kahi kahe pei tho hei saarey sarey barey baarey keliye konse konsi kaunse kaunsi kausa kitney jitney
bakhi baaki baki bajaay bajaye bajaaye dwara khabardar jaldise phirbhi abb kyunke oor dobaara dubara dubaara
kaam-kaaj samaan nazar hojaungi hojaega karsakte karsakta dilasakte mamma ammi abbu abba mausi bua baare bare
huye huwe hue hein hee hu waha yaha dikhraha horaha horahi waali waale bhaari bhari doori duri daud tez taiz
kharaab mene kyaa umeed ummeed ummed aakhiri akhiri aakhri safar chup shant tariqa halki halka halke dvara
jiss jissey usper hosakta hosakti hosakte karden kardena kai milke chahunga chahungi hume sadko sadken kia pas
bhejkar maine jo use hum
""".split())

# English words that are everyday words in Hinglish too. They count as ordinary only in lower case.
LOAN_WORDS = set("""
account accident address admin alarm alarms alert app appointment apply audio auto balance bank bill bills
block blocked book booking branch bus bye call calls cab camera cancel card cards cash change channel charge
charger check cheque class clear click close code college company complaint computer confirm connect contact
copy coupon course credit customer data date debit deliver delivery deposit details dinner discount doctor
document documents download driver driving due email emi emergency event events exam exchange exit extra fail
failed fees file film final fine flight food form free friend full game gas gift group guard gym health hello
hi holiday home hospital hotel hour hours id insurance internet invoice issue item job jam join key laptop
last late leave letter license light limit line link list loan local location lock login lunch mail manager
map market match medical medicine meeting message messages metro mobile movie movies music net network news
normal note notice number offer office officer online open order otp pack parcel park parking party pass
password pay payment pending phone photo pickup pin plan play playlist please police pop post power
prescription price print problem process product profile project queue quick quit rain reason receipt recharge
record refund register reminder reminders rent repeat reply report request reset restaurant result resume
return road room rush salary sale schedule school screen seat security send server service set share shift
shop show sign skip sms song songs sorry speed staff start station status stop street student study support
sunny system tax taxi teacher team temperature test text thank thanks ticket time timer timing timings today
token tomorrow tour traffic train transfer travel trip update upload urgent user van video visa visit voice
wait wake wallet water weather website week weekend wifi work yes chance chances forecast pause highway beach
drive round degree degrees texts training minute minutes delay round lightest door roads times
""".split())

# Day and time words. Dates are masked on purpose, so these stay inside a DATE_TIME result.
DATE_WORDS = set("""
kal aaj parso parson subah subha shaam sham raat dopahar dopaher baje bajhe din dino dinon hafta hafte hafton
haftey mahina mahine mahiney saal ghanta ghante ghantey ghanton minat somwar somvaar mangalwar budhwar guruwar
shukravar shaniwar raviwar itwaar abhi agla agle agley agli pichhla pichhle pichla pichle ek teen chaar paanch
das
""".split())

# Words that are also names of people or places. They count as ordinary only in lower case.
NAME_LIKE_WORDS = set("""
ana badal bina dala dale din diya gaya geet hawa jane jodi kar kara karen kari kata katni khoji lakhi lane lee
li likhi magar manga mango mata mila mili nazar puri rakhi samay sambhal sham sudhar sukh suna wali zara lake
den dali de kai tak
jan jana jaan jo ola milo teri lao kati leta tarah dino nana ho le dee tod mat kia tera maan maalik lamba giri sona
sakhi umeed la us
""".split())

# Everyday words that are above all names. They never count as ordinary, so that "karan ko batao" stays masked.
NAMES = set("""
das dada deo deon dev dhoni gina jai jake jani janna janya jaya karan kate lana lani lata lea lena leo leon miley mita
raj sara sarkar soni
""".split())

ORDINARY_WORDS = MARKER_WORDS | COMMON_WORDS | {
    stem + ("" if ending == "-" else ending) for stem in VERB_STEMS for ending in VERB_ENDINGS
}
ORDINARY_WORDS -= NAMES
