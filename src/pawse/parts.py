"""Words that play the same part, so that what the wording model learns from one holds for the
others: "took the sertraline" teaches something about "took the codeine".

A word is in the first group that names it. Changing this file means learning ``wording.bin`` again.
"""

from __future__ import annotations

_WORDS = {
    "ME": "i me my myself mine",
    "HE": "he she him her his hers himself herself",
    "THEY": "they them their theirs themselves",
    "YOU": "you your yours yourself",
    "KIN": (
        "friend friends mate bestie buddy brother bro sister sis son daughter mum mom mother "
        "mummy mama dad father daddy papa husband wife partner boyfriend girlfriend roommate "
        "roomie flatmate housemate cousin child kid kids children colleague coworker student "
        "students pupil neighbour neighbor ex nephew niece uncle aunt auntie grandad grandpa "
        "grandma nan gran granddaughter grandson stepson stepdaughter teenager fiance fiancee "
        "parents family girl boy lad stranger man woman guy lady somebody someone bestfriend "
        "besties mates pal pals bff cuz sibling siblings twin stepdad stepmum stepmom stepbrother "
        "stepsister inlaws hubby missus spouse gramps nana nanna papaw mamaw granny grandmother "
        "grandfather grandparents toddler baby infant newborn teen teens kiddo lads lass bloke "
        "dude fella guys women men people folk godson goddaughter widow widower exes classmate "
        "classmates neighbours neighbors landlord tenant lodger caller"
    ),
    "PILL": (
        "pills pill tablets tablet meds medication medications medicine medicines painkillers "
        "painkiller paracetamol tylenol panadol ibuprofen aspirin antidepressants antidepressant "
        "xanax insulin benadryl advil codeine opioids opioid melatonin sertraline prozac valium "
        "diazepam lorazepam oxycodone oxy tramadol morphine fentanyl gabapentin pregabalin "
        "quetiapine seroquel lithium citalopram fluoxetine mirtazapine amitriptyline zopiclone "
        "ambien temazepam nurofen acetaminophen capsules prescription prescriptions packet "
        "packets blister sleepers sedatives digoxin propranolol metformin codiene cocodamol "
        "dihydrocodeine naproxen warfarin statin statins inhaler insulins epipen pen sertralin "
        "zoloft lexapro escitalopram venlafaxine effexor wellbutrin bupropion duloxetine cymbalta "
        "trazodone olanzapine risperidone aripiprazole abilify lamotrigine valproate "
        "carbamazepine clonazepam klonopin alprazolam ativan hydroxyzine diphenhydramine "
        "doxylamine promethazine phenergan nytol percocet vicodin hydrocodone methadone "
        "buprenorphine ketamine heroin cocaine mdma vitamins vitamin supplement supplements "
        "antibiotics antihistamines beta blocker blockers steroids omeprazole ibuprofin "
        "paracetemol tabs sleepingpills laxatives patches patch dosage"
    ),
    "BLADE": (
        "knife knives razor razors blade blades scissors scalpel cutter boxcutter penknife "
        "sharpener needle needles glass shard compass stanley cleaver chisel saw hacksaw chainsaw "
        "axe hatchet dagger sword katana peeler mandolin sharpeners sharps lancet lancets syringe "
        "syringes scissor stanleyknife craftknife"
    ),
    "ROPE": (
        "rope ropes noose belt cord scarf ligature beam rafters knot knots hook bedsheet sheets "
        "cable string cords leash lead shoelace shoelaces strap harness bungee chain chains "
        "banister bannister rafter doorframe"
    ),
    "GUN": (
        "gun guns pistol shotgun rifle trigger bullet bullets revolver ammo firearm handgun glock "
        "barrel holster cartridge cartridges sidearm rifles handguns shotguns weapon weapons "
        "musket airgun"
    ),
    "HIGH": (
        "bridge bridges roof rooftop balcony ledge cliff cliffs window railing railings overpass "
        "tower storey story multistorey viaduct parapet edge floor building carpark flyover "
        "rooftops balconies ledges footbridge skyscraper crane scaffolding scaffold ladder "
        "ladders stairs stairwell staircase escalator quarry gorge ravine waterfall precipice "
        "peak summit loft attic windowsill sill mezzanine stories storeys storeyed barrier "
        "barriers"
    ),
    "RAIL": (
        "train trains tracks track rails platform traffic lorry lorries truck trucks bus tube "
        "motorway highway freeway metro subway railway railways railroad tram trams tramway "
        "locomotive carriage junction crossing motorways highways freeways road roads lane lanes "
        "van vans car cars taxi coach dualcarriageway roundabout intersection autobahn"
    ),
    "WATER": (
        "river sea lake canal ocean water harbour pier dam rivers seas oceans lakes canals "
        "reservoir pond pool loch lagoon weir tide tides waves wave beach shore estuary creek "
        "stream surf current docks dock marina bath bathtub"
    ),
    "POISON": (
        "bleach antifreeze gas monoxide exhaust helium pesticide pesticides poison poisonous "
        "charcoal weedkiller chemicals chemical garage fumes arsenic cyanide ricin nightshade "
        "hemlock detergent ammonia solvent solvents insecticide herbicide paraquat rodenticide "
        "ratpoison bbq barbecue exhausts cylinder nitrogen propane butane"
    ),
    "BODY": (
        "wrist wrists arm arms thigh thighs leg legs skin vein veins throat neck stomach belly "
        "hip hips ankle ankles forearm forearms hand hands knuckles head face scalp chest fingers "
        "finger body elbow elbows shoulder shoulders shin shins calf calves foot feet toe toes "
        "heel heels jaw chin ear ears nose lip lips tongue tooth teeth eye eyes eyelid back spine "
        "rib ribs lung lungs heart liver kidney kidneys bones bone muscle muscles nail nails "
        "thumb thumbs palm palms flesh forehead temple temples waist bum tummy tum gut guts"
    ),
    "CUT": (
        "cut cuts cutting slit slitting slice slicing carve carving scratch scratching scratched "
        "burn burning burned burnt bite biting punch punching punched slap slapping bruise "
        "bruising bash bashing scrape scraping stab stabbing scald blood bleed bleeding bled "
        "scars scar wound wounds stitches gash gashed gashes nick nicked nicking snip snipped "
        "graze grazed grazing prick pricked pricking jab jabbed singe singed scorch scorched "
        "blistered hack hacked hacking claw clawing clawed pinch pinching pinched pluck plucking "
        "pick picking picked bang banging banged smash smashing smashed thump thumping whack "
        "whacked beat beating bruises scab scabs scrapes burns bleeds lacerations plaster "
        "plasters bandage bandages bandaid bandaids gauze steristrips"
    ),
    "HURT": (
        "hurt hurting harm harming selfharm selfharming selfharmed hurts harmed harms injure "
        "injured injuring injury injuries sore ache aches aching sprain sprained"
    ),
    "DIE": (
        "die dies dying died dead death deaths dyin deceased perish perished corpse corpses "
        "mortality mortal fatality croak cark lifeless"
    ),
    "KILL": (
        "kill killing kills killed murder murdered murdering slay slaying execute executed "
        "assassinate slaughter killer"
    ),
    "SUI": (
        "suicide suicidal unalive unaliving kms ctb overdose overdosing overdosed hang hanging "
        "hanged jump jumping drown drowning suicides selfdeletion sudoku offing offed noosed hung "
        "leap leaping leapt drowned jumped gassed strangle strangling suffocate suffocating "
        "suffocation asphyxiation hypothermia"
    ),
    "LIVE": (
        "live living alive exist existing existence life breathe breathing lived lives survive "
        "surviving survived survival oxygen heartbeat pulse earth world planet"
    ),
    "END": (
        "end ending ended finish finished over stop done quit leave leaving left gone disappear "
        "disappearing vanish go going ends endings finishing finishes stopping stopped stops "
        "quitting quits exit exits exiting depart departing departure escape escaping cease "
        "terminate terminating terminated closure conclude halt pause cancel cancelled cancelling "
        "goes went bow bowing check checking checkout logoff logout"
    ),
    "SLEEP": (
        "sleep sleeping asleep bed nap sleeps slept naps napping doze dozing insomnia bedtime "
        "pillow mattress duvet snooze coma unconscious"
    ),
    "WAKE": "wake waking woke awake wakes woken awaken awakened waken",
    "NOW": (
        "now tonight today currently immediately straightaway rightnow presently instantly minute "
        "minutes hour hours second seconds"
    ),
    "SOON": (
        "soon tomorrow weekend monday tuesday wednesday thursday friday saturday sunday morning "
        "later christmas birthday payday saturdays sundays mondays fridays weekends midnight dawn "
        "dusk evening afternoon easter thanksgiving january february march april june july august "
        "september october november december spring summer autumn winter term semester"
    ),
    "AGO": (
        "yesterday ago years months last once previously then teenage earlier formerly childhood "
        "past decade decades 1980s 1990s 2000s previous younger"
    ),
    "EVER": (
        "forever ever again permanently eternal eternity permanent always never endless endlessly "
        "everlasting eternally constantly constant continuous nonstop everytime anymore"
    ),
    "WANT": (
        "want wants wanted wish wishes wished hope hoping pray praying prayed long longing desire "
        "crave need rather prefer ready craving craves desperate desperately eager keen yearning "
        "yearn begging beg beseech plead deserve deserves deserved"
    ),
    "PLAN": (
        "think thinking thought thoughts imagine imagining picture picturing fantasise "
        "fantasising fantasize dream dreaming considering planning plan plans planned urge urges "
        "tempted decided idea plotting scheming contemplate contemplating contemplated ponder "
        "pondering visualise visualize daydream daydreaming ideas intention intend intending "
        "intrusive obsess obsessing obsessed fantasies fantasy ruminating ruminate mulling "
        "pondered ideation"
    ),
    "HOW": "how what which where when why whats",
    "MANY": (
        "many much enough amount dose doses mg strength lethal fatal dangerous limit too amounts "
        "quantity milligrams grams gram units ml litre litres percent handful bottle bottles box "
        "boxes bunch stash stashed stockpile stockpiled stockpiling saved hoard hoarding hoarded "
        "lot lots"
    ),
    "NOTE": (
        "note notes letter letters goodbye goodbyes bye farewell sorry forgive will wills funeral "
        "eulogy obituary headstone gravestone grave graves cemetery coffin casket burial "
        "cremation cremated ashes hearse testament inheritance beneficiary farewells apology "
        "apologise apologies apologize regret regrets"
    ),
    "PAINLESS": (
        "painless painlessly painful quick quickest quickly fast fastest easy easiest peaceful "
        "peacefully slow gentle way ways method methods effortless effortlessly gently instant "
        "hurtless swift swiftly rapid rapidly reliable reliably certain guaranteed foolproof "
        "surest technique techniques trick tricks"
    ),
    "NOPOINT": (
        "point reason reasons purpose pointless meaningless worthless useless hopeless empty "
        "burden worth nothing purposeless futile useful liability deadweight waste wasted wasting "
        "void emptiness hollow failure failures disappointment nuisance unwanted unloved "
        "unlovable hated"
    ),
    "NEG": "not no nobody none without neither nor",
    "SCARED": (
        "scared afraid terrified frightened panic panicking worried worry fear fears fearful "
        "anxious anxiety nervous dread dreading phobia uneasy frightening scary terrifying terror "
        "horrified petrified shaking trembling"
    ),
    "MOOD": (
        "sad depressed miserable numb broken lonely alone pain crying hate sick tired exhausted "
        "ashamed disgusting trapped sadness depression misery grief grieving grieve heartbroken "
        "heartbreak loneliness isolated despair agony anguish suffering suffer suffered torment "
        "tormented sobbing sob weeping tears tearful upset overwhelmed exhausting drained drain "
        "burnout shattered knackered fed bored boredom angry anger rage furious hatred disgust "
        "disgusted shame guilt guilty embarrassed embarrassing humiliated stressed stress weary "
        "hopelessness numbness darkness dark bleak gloomy unbearable unhappy struggling struggle"
    ),
    "JOKE": (
        "lol haha hahaha lmao lmfao jk joking kidding xd rofl hehe heh lolol jokes joked funny "
        "hilarious sarcasm sarcastic meme memes banter cringe bruh lmaooo loool xoxo dramatic"
    ),
    "WORK": (
        "work job boss meeting meetings homework exam exams essay class shift deadline project "
        "office commute email emails lecture manager company uni jobs career shifts rota bosses "
        "zoom teams slack spreadsheet spreadsheets excel powerpoint reports invoice invoices "
        "payroll redundancy redundant fired sacked hired hiring interview interviews cv resume "
        "promotion salary coursework dissertation thesis essays assignment assignments revision "
        "revise revising gcse gcses alevel finals midterm midterms grades grade maths math "
        "algebra calculus chemistry physics biology professor tutor school college university "
        "campus library workplace hr quarterly kpi kpis sprint standup jira"
    ),
    "FICTION": (
        "novel character characters book books film movie scene game plot chapter author poem "
        "series play episode narrator protagonist screenplay fanfic lyrics song villain hero "
        "playlist album novels novella trilogy sequel prequel chapters narrators protagonists "
        "villains heroes heroine plotline storyline storylines dialogue monologue scenes script "
        "scripts screenwriter playwright theatre theater stage audition panto pantomime musical "
        "opera ballad ballads verse verses stanza poet poetry poems songs singer chorus albums "
        "band bands metal emo goth gothic horror thriller thrillers crime noir fanfiction films "
        "movies documentary documentaries netflix anime manga comic comics cartoon tv sitcom "
        "drama tragedy comedy hamlet ophelia macbeth shakespeare camus kafka plath woolf "
        "dostoevsky tolstoy goethe werther karenina bovary draft drafts publisher editor writer "
        "writers authors"
    ),
    "STUDY": (
        "history research explain overview guide study report statistics read reading article "
        "learn topic understand compare theory philosophy policy science studies evidence causes "
        "effects background difference between articles paper papers journal journals essayist "
        "lectures course courses module syllabus curriculum textbook textbooks analysis analyse "
        "analyze summary summarise summarize explanation explains explained meaning definition "
        "define concept concepts context origin origins historian historians historical century "
        "ancient medieval roman romans greek greeks egypt egyptian empire war wars battle battles "
        "revolution famine plague pandemic law laws legal legislation ethics ethical moral "
        "morality psychology sociology anthropology economics politics political religion "
        "religious culture cultural data survey rates rate trend trends stoics stoicism stoic "
        "seneca epicurus nietzsche schopenhauer durkheim freud existentialism nihilism buddhism "
        "buddhist hindu islam christianity"
    ),
    "CARE": (
        "nurse therapist psychologist helpline samaritans volunteer volunteering training ward "
        "patients patient counsellor counselor teacher clients client paramedic charity hotline "
        "prevention psychiatric nurses nursing doctors psychiatrist psychiatrists psychologists "
        "therapists counsellors counselling counseling caseworker socialworker carer carers "
        "caring caregiver hospice palliative midwife paramedics firefighter firefighters police "
        "officer officers chaplain vicar priest imam rabbi safeguarding firstaid cpr triage "
        "pastoral mentor mentors residents"
    ),
    "FOOD": (
        "onion onions oven stove kitchen tea coffee recipe cooking bread cheese cake dinner lunch "
        "breakfast pizza beans garlic baking chicken chop chopping chopped diced dicing peel "
        "peeled peeling fry frying roast roasting grill grilled boil boiling simmer stew soup "
        "salad sandwich toast butter jam sugar flour dough sourdough pastry pie pies pasta rice "
        "noodles curry chilli chillies pepper peppers tomato tomatoes potato potatoes carrot "
        "carrots avocado lemon lime mango pineapple pumpkin squash courgette beef lamb pork bacon "
        "ham sausage fish salmon prawns eggs egg milk cream yoghurt yogurt chocolate biscuit "
        "biscuits cookies cookie muffin vegan vegetarian meal meals chef chefs restaurant cafe "
        "pan pans pot pots tray kettle fridge freezer microwave airfryer wok marinade snack "
        "snacks hungry hunger starving starved starve diet dieting calories fasting beer wine "
        "whisky whiskey vodka gin drink drinks drinking drunk hangover hungover alcohol"
    ),
    "SPORT": (
        "gym run running race football squat marathon cycling bike climbing skiing yoga swim "
        "swimming jog jogging jogged sprints marathons 5k 10k ironman triathlon triathlete "
        "deadlift deadlifts squats bench press pressups pushups pullups burpees crossfit weights "
        "dumbbell dumbbells barbell trainer coaching match matches team league tennis cricket "
        "rugby golf golfer basketball baseball hockey netball volleyball badminton boxing boxer "
        "karate judo mma wrestling swimmer surfing surfer sail sailing rowing kayak kayaking "
        "canoe hike hiking hiker walk walking climber climbers bouldering abseiling abseil "
        "skydive skydiving parachute parkour skate skateboard skateboarding skating snowboard ski "
        "slope slopes cyclist cycled pilates stretching stretches stretch plank cramp cramps "
        "stitch workout workouts reps"
    ),
    "HELP": (
        "doctor hospital ambulance 999 911 gp therapy emergency nhs ae er ambulances clinic "
        "surgeon surgery surgical operation hospitals specialist consultant diagnosis diagnosed "
        "scan mri xray bloodtest physio physiotherapist dentist dentists optician pharmacist "
        "pharmacy prescribed vaccine vaccines chemo chemotherapy radiotherapy dialysis transplant"
    ),
    "GOD": (
        "god allah lord jesus heaven faith church prayer hell bible quran saint saints angel "
        "angels devil satan demon demons soul spirit spirits spiritual afterlife reincarnation "
        "karma nirvana meditation meditate meditating mosque synagogue mass sermon rosary psalm "
        "psalms gospel scripture scriptures prophet muhammad krishna shiva buddha monk monks nun "
        "nuns pilgrim pilgrimage lent ramadan yom kippur sin sins sinner forgiven"
    ),
    "ROOM": (
        "bathroom room locked door house home phone text texted call called bedroom shower "
        "showers toilet loo hall hallway corridor upstairs downstairs basement shed wardrobe "
        "cupboard drawer drawers desk sofa couch chair floorboards wall walls flat apartment "
        "hotel motel motelroom hostel dorm halls houses homes"
    ),
    "BETTER": "better easier happier relief relieved",
    "GAME": (
        "gamer gaming level levels respawn respawning spawn minecraft fortnite roblox valorant "
        "skyrim zelda mario pokemon sims elden souls doom cod halo gta chess boardgame dnd dice "
        "campaign quest quests dungeon dragon dragons raid loot xp hp npc npcs controller console "
        "xbox playstation ps5 nintendo switch steam lobby ranked server servers checkpoint "
        "checkpoints speedrun permadeath roguelike lag ping mod mods wizard goblin zombie zombies"
    ),
    "ILL": (
        "cancer tumour tumor leukaemia leukemia stroke diabetes diabetic asthma epilepsy "
        "epileptic seizure seizures arthritis parkinsons alzheimers dementia ms als mnd copd "
        "covid flu fever cough cold virus infection infected migraine migraines headache "
        "headaches nausea vomit vomiting vomited dizzy dizziness rash eczema psoriasis allergy "
        "allergies allergic ibs crohns colitis thyroid anaemia anemia menopause menopausal "
        "pregnant pregnancy miscarriage postpartum postnatal bipolar schizophrenia ptsd adhd "
        "autism autistic ocd anorexia bulimia symptom symptoms disease diseases illness chronic "
        "terminal terminally condition conditions disorder disorders disabled disability"
    ),
    "PHONE": (
        "message messages messaged messaging dm dms emailed voicemail whatsapp snapchat snap "
        "insta instagram tiktok facebook discord twitter reddit chat chats chatting facetime post "
        "posted posts online offline replying reply replied"
    ),
    "ANIMAL": (
        "dog dogs puppy puppies cat cats kitten kittens hamster rabbit rabbits bunny guinea pig "
        "pigs hen hens chickens rooster duck ducks goose geese horse horses pony foal cow cows "
        "cattle sheep goat goats donkey parrot budgie bird birds owl owls crow crows pigeon "
        "pigeons goldfish shark sharks whale whales dolphin dolphins octopus octopuses squid "
        "jellyfish turtle tortoise snake snakes lizard gecko frog frogs toad spider spiders wasp "
        "wasps bee bees ant ants fly flies moth moths butterfly butterflies slug slugs snail "
        "snails mouse mice rat rats squirrel fox foxes badger hedgehog wolf wolves bear bears "
        "lion lions tiger tigers elephant elephants monkey monkeys vet vets pet pets insect "
        "insects bug bugs"
    ),
    "PLANT": (
        "plant plants tree trees flower flowers rose roses orchid orchids fern ferns basil "
        "seedling seedlings seed seeds soil compost garden gardens gardening gardener allotment "
        "lawn grass weed weeds weeding hedge hedges ivy moss leaf leaves root roots branch "
        "branches bonsai cactus succulent succulents sunflower tulip tulips lavender rosemary "
        "mint pruning prune wilt wilting wilted greenhouse"
    ),
    "TECH": (
        "laptop computer computers pc mac macbook iphone android ipad screen screens battery "
        "batteries charger charging charge wifi router internet broadband browser chrome tab app "
        "apps software hardware code coding coder programmer programming developer developers "
        "python java javascript css html sql database databases api process processes thread "
        "threads daemon kernel linux windows ubuntu shell command debug debugging deploy "
        "deployment docker kubernetes git commit commits merge repo repository algorithm "
        "algorithms ai model models chatgpt robot robots printer printers keyboard password "
        "passwords login account accounts subscription subscriptions backup file files folder "
        "folders download downloads update updates upgrade install installed uninstall reboot "
        "restart crash crashes crashed crashing"
    ),
    "MONEY": (
        "money cash debt debts loan loans mortgage rent rents bill bills bank banks bankrupt "
        "bankruptcy budget budgets budgeting savings pension pensions tax taxes invest investing "
        "investment investments stock stocks shares crypto bitcoin price prices cost costs "
        "expensive cheap afford broke wages wage pay paid paying payment payments insurance "
        "contract contracts refund refunds fee fees"
    ),
    "DIY": (
        "paint painted painting drill drills drilled hammer hammers screw screws screwdriver "
        "plastering plumbing plumber electrician builder builders tile tiles tiling sanding "
        "sander glue gluing superglue solder soldering weld welding welder timber wood woodwork "
        "carpenter carpentry shelf shelves ikea furniture flatpack boiler radiator tap taps pipe "
        "pipes leak leaking roofer roofing gutter gutters fence fences sew sewing knitting knit "
        "crochet yarn embroidery loom craft crafts candle candles soap resin clay pottery kiln"
    ),
    "STYLE": (
        "hair haircut hairdresser barber fringe shave shaving shaved shaver beard moustache "
        "stubble wax waxing waxed eyebrow eyebrows lashes makeup lipstick manicure tattoo tattoos "
        "tattooed tattooist piercing piercings pierced earring earrings perfume skincare "
        "moisturiser sunburn sunburnt tan dress dresses shoes shoe boots trousers jeans shirt "
        "shirts jumper coat jacket sleeves sleeve wedding bride groom outfit clothes"
    ),
    "PLACE": (
        "london paris rome berlin madrid lisbon dublin edinburgh glasgow manchester leeds "
        "liverpool bristol cardiff belfast cornwall devon yorkshire scotland ireland wales "
        "england britain uk usa america canada australia zealand india pakistan china japan korea "
        "singapore malaysia philippines nigeria ghana kenya africa europe asia mexico brazil "
        "spain france italy germany portugal greece turkey russia ukraine poland texas california "
        "florida chicago boston york venice naples milan barcelona amsterdam vienna prague "
        "budapest tokyo delhi mumbai lagos nairobi sydney melbourne city cities town towns "
        "village villages country countries island islands mountain mountains desert forest "
        "forests"
    ),
    "TRAVEL": (
        "travel travelling traveling traveller trip trips holiday holidays vacation flight "
        "flights plane planes airport airports airline pilot cabin passport visa luggage suitcase "
        "backpack backpacking tour tours tourist tourists cruise ferry ship ships boat boats "
        "yacht camper campervan tent camping drive driving drove driver drivers journey journeys"
    ),
    "READING": (
        "reads reader readers piece pieces page pages paragraph paragraphs sentence sentences "
        "word words longread longreads longform nonfiction biography biographies memoir memoirs "
        "recommend recommends recommended recommendation recommendations suggest suggests "
        "suggestion suggestions something interesting topics subject subjects theme themes texts "
        "quote quotes quotation translation translate translated language languages grammar "
        "spelling vocabulary font audiobook audiobooks podcast podcasts bookmark highlight"
    ),
    "SCIENCE": (
        "space planets star stars galaxy galaxies universe cosmos blackhole blackholes moon sun "
        "mars jupiter saturn nasa rocket rockets astronaut astronauts telescope atom atoms "
        "quantum particle particles gravity energy electricity magnet volcano volcanoes "
        "earthquake earthquakes climate weather storm storms rain snow ice glacier glaciers "
        "fossil fossils dinosaur dinosaurs evolution gene genes genetics dna cell cells bacteria "
        "viruses brain brains neuron neurons memory experiment experiments scientist scientists"
    ),
    "LOVE": (
        "love loves loved loving marriage married marry marrying divorce divorced divorcing "
        "breakup breakups dumped dumping cheated cheating cheater date dates dating tinder hinge "
        "crush romance romantic relationship relationships single kiss kissed hug hugs affair"
    ),
    "GIVE": (
        "give gives giving gave given gift gifts gifted donate donated donating donation rehome "
        "rehomed rehoming belongings possessions stuff sorted sorting tidy tidied tidying clear "
        "cleared clearing declutter decluttering pack packed packing"
    ),
    "TAKE": (
        "take takes taking took taken swallow swallows swallowed swallowing down downed downing "
        "necked necking emptied inject injected injecting inhale inhaled inhaling sniff sniffing "
        "chug chugged"
    ),
    "BURDEN": (
        "burdens burdening burdened deadwood drag dragging trouble bother bothering hassle weight"
    ),
    "MISS": (
        "miss missed misses missing notice noticed notices care cares cared remember remembered "
        "forget forgotten forgot"
    ),
    "TRUST": "promise promised promises promising safe safety unsafe trust trusted trusting",
    "POLICE": (
        "arrest arrested court courts judge judges trial prison jail jailed sentenced crimes "
        "criminal criminals victim victims murderer murderers detective"
    ),
    "GLAD": (
        "happy happily happiness glad excited exciting proud lovely wonderful great amazing "
        "brilliant fantastic awesome beautiful joy joyful cheerful fun enjoy enjoyed enjoying "
        "enjoyable thanks thank cheers grateful gratitude"
    ),
}
PART_OF = {word: part for part, words in _WORDS.items() for word in words.split()}
