"""
DIP Diet Knowledge Base — comprehensive diet, food, and lifestyle data
embedded as structured text documents for RAG ingestion.
"""

DIP_DIET_DOCUMENTS = [
    {
        "id": "dip_001",
        "title": "Introduction to DIP Diet",
        "category": "fundamentals",
        "content": """
The DIP Diet (Disciplined & Intelligent Plan) is a plant-based, whole-food dietary approach
developed by Dr. Biswaroop Roy Chowdhury. It emphasizes consuming raw, unprocessed fruits
and vegetables at specific times of the day in precise quantities.

Core Philosophy:
- The human body is designed to consume natural foods in their raw state.
- Cooking destroys enzymes and reduces nutritional value.
- The 3-meal structure follows circadian biology.
- Disease reversal is possible through disciplined nutritional habits.

Three Pillars of DIP Diet:
1. BREAKFAST (Plate 1): Fruits only — at least 4-6 pieces of different seasonal fruits.
2. LUNCH (Plate 2): Raw vegetables (50%) + any cooked food (50%).
3. DINNER (Plate 3): Raw vegetables (50%) + any cooked food (50%).

Key Rule — "The DIP Plate Formula":
- Plate size is fixed at 12 inches diameter.
- Half the plate must always be raw fruits or vegetables.
- No calorie counting; portion is determined by hunger saturation.
- Eat until naturally full (no forced restriction).

Benefits documented in clinical research:
- Reversal of Type 2 Diabetes within 72 hours in some cases.
- Significant reduction in blood pressure.
- Weight normalization without calorie restriction.
- Improved gut microbiome diversity.
- Reduced inflammation markers.
"""
    },
    {
        "id": "dip_002",
        "title": "DIP Diet Breakfast Guide — Plate 1",
        "category": "meals",
        "content": """
DIP Diet Breakfast (Plate 1) — The Fruit Plate

Timing: Within 30 minutes of waking up (ideally 7:00–9:00 AM)

What to eat:
- 4 to 6 different seasonal fruits
- Minimum 3–4 types of fruits per breakfast
- Fruits should be fresh, ripe, and locally sourced when possible

Recommended Fruits:
Tropical: Banana, Papaya, Mango, Pineapple, Guava, Jackfruit
Citrus: Orange, Mosambi (Sweet Lime), Lemon, Grapefruit
Berries: Strawberry, Blueberry, Raspberry, Amla (Indian Gooseberry)
Stone Fruits: Apple, Pear, Peach, Plum, Cherry
Melon: Watermelon, Muskmelon, Cantaloupe

Quantity Guidelines:
- Banana: 2–3 medium
- Apple: 1–2 medium
- Orange: 2 large
- Papaya: 2 cups chopped
- Mango: 1 large or 2 small
- Watermelon: 2–3 cups

What NOT to eat at breakfast:
- No cooked food
- No tea, coffee, or dairy
- No processed juices
- No bread, roti, or cereal

Special Notes:
- Diabetic patients should start with low-GI fruits: guava, jamun, amla, apple.
- Seasonal and local fruits are preferred over imported ones.
- Do not mix fruit with milk or yogurt.
- Plain water is encouraged before and after.
"""
    },
    {
        "id": "dip_003",
        "title": "DIP Diet Lunch Guide — Plate 2",
        "category": "meals",
        "content": """
DIP Diet Lunch (Plate 2) — The 50/50 Plate

Timing: 12:00 PM – 2:00 PM (optimal digestive window)

Structure: 50% Raw Vegetables + 50% Cooked Food

RAW HALF (Must-Have):
Fill exactly half the plate with raw, uncooked vegetables.
Recommended raw vegetables:
- Cucumber (excellent hydration, zero calories)
- Tomato (lycopene, Vitamin C)
- Carrot (beta-carotene)
- Capsicum/Bell Pepper (Vitamin C, antioxidants)
- Radish (digestive enzymes)
- Beetroot (nitrates, iron)
- Onion (quercetin, anti-inflammatory)
- Lettuce/Spinach/Arugula (folate, iron)
- Cabbage (Vitamin K, fiber)
- Broccoli (sulforaphane, cancer prevention)

COOKED HALF (50%):
Any home-cooked food in moderate quantity:
- Dal (lentils/legumes): Moong, Masoor, Chana
- Sabzi (cooked vegetables): any vegetable curry
- Roti (1–2) or Brown Rice (small serving)
- Khichdi (rice + lentil porridge)
- Steamed vegetables

Dressings and Enhancers (acceptable):
- Lemon juice
- Rock salt (saindhav namak)
- Cold-pressed oils (coconut, flaxseed, olive) — in moderation
- Turmeric, cumin, coriander, pepper (spices)
- Fresh herbs: coriander leaves, mint, basil

What to avoid:
- Deep fried foods
- Refined flour (maida) products
- Packaged/processed foods
- Sugary beverages
- Excessive oil
"""
    },
    {
        "id": "dip_004",
        "title": "DIP Diet Dinner Guide — Plate 3",
        "category": "meals",
        "content": """
DIP Diet Dinner (Plate 3) — Light Evening Meal

Timing: 6:00 PM – 7:30 PM (at least 2 hours before sleep)
Key Principle: Dinner should be the LIGHTEST meal of the day.

Structure: 50% Raw Vegetables + 50% Light Cooked Food

RAW HALF:
Same variety as lunch. Emphasize cooling, hydrating vegetables at night:
- Cucumber
- Lettuce/Leafy greens
- Tomato
- Sprouts (moong, methi, alfalfa) — excellent protein source
- Mint leaves

COOKED HALF (keep it light):
- Vegetable soup (without cream)
- Moong dal soup
- Steamed rice with dal
- One roti with light sabzi
- Idli/Dosa (South Indian) — fermented grains are excellent

Avoid at Dinner:
- Heavy proteins (paneer, rajma in large amounts)
- Deep fried foods
- Sweets or desserts
- Excess grains

Post-Dinner:
- Walk for 15–20 minutes after dinner
- No food after 8:00 PM
- Warm water or herbal tea (tulsi, ginger) is acceptable

Sleep: Aim for 10:00 PM bedtime for circadian alignment.
"""
    },
    {
        "id": "dip_005",
        "title": "DIP Diet for Diabetes Management",
        "category": "medical_conditions",
        "content": """
DIP Diet Protocol for Diabetes (Type 2) Management

Clinical Evidence:
Dr. Biswaroop Roy Chowdhury's clinical trials show that DIP Diet can reverse
Type 2 Diabetes within 72 hours in many patients by:
1. Eliminating refined carbohydrates that spike blood sugar
2. Providing high-fiber fruits and vegetables that slow glucose absorption
3. Raw vegetables have extremely low glycemic index

Diabetes-Specific DIP Rules:

BREAKFAST — Low Glycemic Fruits Only:
- Guava (GI: 12)
- Jamun/Java Plum (GI: 25)
- Amla/Indian Gooseberry (GI: 15)
- Apple (GI: 36)
- Pear (GI: 38)
- Berries (GI: 25–40)
- Avoid: Mango, Banana, Grapes, Pineapple initially
- Quantity: 4–6 fruits, eat slowly

LUNCH:
- Raw vegetables must be 50% of plate
- Include bitter gourd (karela) — natural insulin regulator
- Include fenugreek seeds soaked overnight
- Include cinnamon in food
- Reduce grain portion gradually
- Replace white rice with red/black rice

DINNER:
- Keep very light
- Focus on raw salads with sprouts
- Moong dal soup is excellent

Monitoring:
- Check fasting blood sugar daily in the first week
- Most patients see normalization in 3–7 days
- Medications should be monitored by a doctor as doses may need reduction

Foods with Anti-diabetic Properties (include daily):
- Bitter gourd (karela)
- Fenugreek (methi) seeds and leaves
- Amla
- Cinnamon
- Turmeric
- Jamun
- Gurmar leaves
"""
    },
    {
        "id": "dip_006",
        "title": "DIP Diet for Weight Loss",
        "category": "medical_conditions",
        "content": """
DIP Diet Weight Loss Protocol

Philosophy:
DIP Diet does NOT rely on calorie restriction. Instead, it corrects the body's
hormonal environment (insulin resistance) and improves metabolism through:
1. High water content foods (fruits + raw veggies) = volume without calories
2. High fiber = satiety signals to brain
3. No refined sugars = no insulin spikes = fat burning mode

Expected Weight Loss Timeline:
- Week 1: 1–3 kg (mostly water weight and inflammation reduction)
- Month 1: 3–6 kg on average
- Month 3: Steady 1–2 kg/month
- Long term: Natural weight homeostasis

Key Weight Loss Foods in DIP:
Fruits: Watermelon, Papaya, Orange, Berries, Apple
Vegetables: Cucumber, Lettuce, Spinach, Cabbage, Broccoli, Celery
Proteins: Sprouts, Moong Dal, Soaked Legumes
Spices: Turmeric, Ginger, Cinnamon, Black Pepper

Anti-weight-loss foods to ELIMINATE:
- Refined flour (white bread, pasta, maida roti)
- Refined sugar, sweets, mithai
- Packaged snacks, chips, biscuits
- Dairy (especially full-fat milk, paneer in excess)
- Alcohol
- Sugary beverages (cola, juice with sugar)

Exercise Integration:
- Morning: 30-minute brisk walk BEFORE breakfast
- Post-lunch: 10-minute walk
- Post-dinner: 15-minute walk
- Yoga: Surya Namaskar 5–10 rounds daily

Water Intake:
- Minimum 3 liters per day
- 2 glasses warm water first thing in morning
- Coconut water 1 glass mid-morning (optional)
"""
    },
    {
        "id": "dip_007",
        "title": "DIP Diet Approved Foods — Complete List",
        "category": "food_list",
        "content": """
Complete DIP Diet Approved Foods Reference

CATEGORY 1 — FRUITS (Eat freely at breakfast):
Tropical: Banana, Mango, Papaya, Pineapple, Guava, Jackfruit, Litchi, Chikoo
Citrus: Orange, Mosambi, Lemon, Lime, Grapefruit, Tangerine
Berries: Strawberry, Blueberry, Raspberry, Blackberry, Amla, Jamun
Melons: Watermelon, Muskmelon, Honeydew
Other: Apple, Pear, Peach, Plum, Cherry, Fig, Pomegranate, Kiwi, Avocado, Coconut

CATEGORY 2 — RAW VEGETABLES (50% of lunch and dinner):
Leafy: Spinach, Lettuce, Arugula, Kale, Methi, Amaranth, Cabbage, Bok Choy
Root: Carrot, Beetroot, Radish, Turnip
Cruciferous: Broccoli, Cauliflower (raw), Brussels Sprouts
Vine: Cucumber, Tomato, Capsicum, Zucchini (raw)
Other: Onion, Garlic, Ginger, Celery, Asparagus, Corn (raw)
Sprouts: Moong, Alfalfa, Fenugreek, Chickpea, Sunflower

CATEGORY 3 — COOKED FOODS (50% of lunch/dinner):
Legumes: Moong Dal, Masoor Dal, Chana Dal, Toor Dal, Rajma, Chana
Grains: Brown Rice, Red Rice, Bajra, Jowar, Ragi, Oats (plain)
Vegetables (cooked): Any sabzi without excessive oil
Fermented: Idli, Dosa, Dhokla, Kanji

CATEGORY 4 — CONDIMENTS AND SPICES (use freely):
Turmeric, Cumin, Coriander, Fennel, Cardamom, Cinnamon, Clove
Black Pepper, Rock Salt, Ajwain, Fenugreek seeds
Fresh herbs: Coriander leaves, Mint, Basil, Curry leaves

CATEGORY 5 — OILS (limited, cold-pressed only):
Coconut oil, Flaxseed oil, Mustard oil, Olive oil
Quantity: Max 1–2 teaspoons per meal

FOODS TO COMPLETELY AVOID:
- White sugar and all sugar products
- Refined flour (maida) in any form
- Packaged and processed foods
- Dairy (especially milk, cheese, butter in large amounts)
- Non-vegetarian food (DIP is primarily plant-based)
- Tea, Coffee (or limit to 1 cup green tea/herbal tea)
- Alcohol
- Soft drinks and packaged juices
"""
    },
    {
        "id": "dip_008",
        "title": "DIP Diet Lifestyle and Daily Routine",
        "category": "lifestyle",
        "content": """
The DIP Diet Daily Lifestyle Protocol

MORNING ROUTINE (5:30 AM – 9:00 AM):
5:30–6:00 AM: Wake up. Drink 2 glasses of warm water (with lemon optional).
6:00–6:30 AM: 30-minute morning walk or yoga/exercise.
6:30–7:00 AM: Meditation or breathing exercises (Pranayama).
7:00–8:00 AM: BREAKFAST — Fruit Plate (Plate 1). Eat mindfully, no screens.
8:00–9:00 AM: Work/daily activities begin.

MIDDAY ROUTINE (12:00 PM – 2:00 PM):
12:00 PM: LUNCH — 50/50 Plate (Plate 2).
Chew each bite 32 times (saturation signal improvement).
12:30 PM: 10-minute walk after lunch.
2:00–5:00 PM: Work + adequate hydration (water, coconut water).

EVENING ROUTINE (5:00 PM – 10:00 PM):
5:00 PM: Light exercise or walk.
5:30 PM: Mid-evening — fruit or coconut water if hungry.
6:30–7:30 PM: DINNER — Light 50/50 Plate (Plate 3).
7:45 PM: 15–20 minute evening walk.
9:00 PM: Wind down. No screens 1 hour before bed.
10:00 PM: Sleep.

SLEEP:
Target 7–8 hours of quality sleep.
Consistent sleep-wake schedule strengthens circadian rhythm.
Dark, cool room preferred.

WATER PROTOCOL:
- Daily minimum: 3 liters
- First morning: 2 glasses warm water
- Before each meal: 1 glass water (20 minutes before)
- No water DURING meals (dilutes digestive enzymes)
- After meals: Wait 30 minutes before drinking water

STRESS MANAGEMENT:
- Daily meditation 15–20 minutes
- Breathing exercise: 4-7-8 breathing technique
- Gratitude journaling
- Digital detox: no phone 1 hour after waking and before sleep

SUNLIGHT:
- Morning sunlight exposure: 15–20 minutes (Vitamin D synthesis)
- Walk barefoot on grass when possible (earthing)
"""
    },
    {
        "id": "dip_009",
        "title": "DIP Diet Food Substitutions and Swaps",
        "category": "substitutions",
        "content": """
DIP Diet Smart Food Substitutions

FOR COMMON CRAVINGS:
Sweet craving → Dates, Figs, Raisins (in moderation), Banana
Salty snack → Cucumber with rock salt and lemon, Roasted chana
Fried snack → Watermelon, Raw carrot sticks, Sprouted moong
Tea/Coffee → Green tea, Tulsi tea, Ginger-lemon water, Coconut water
Soft drink → Coconut water, Fruit-infused water, Buttermilk (limited)

GRAIN SWAPS:
White rice → Brown rice, Red rice, Millets (Bajra, Jowar, Ragi)
White bread → No bread, or occasional multigrain roti
Maida roti → Whole wheat roti, Jowar roti, Bajra roti
Regular pasta → Zucchini noodles, Vegetable-based alternatives
Cornflakes → Oats (plain), Fruit bowl

PROTEIN SWAPS:
Paneer (cottage cheese) → Tofu, Sprouted legumes, Soaked legumes
Egg → Sprouted moong + seeds, Tofu scramble
Meat → Jackfruit (texture), Mushroom, Sprouted legumes
Protein powder → Soaked overnight legumes, Hemp seeds

OIL AND FAT SWAPS:
Refined oil → Cold-pressed coconut oil, Mustard oil, Flaxseed oil
Butter → Avocado paste, Coconut paste
Cream → Cashew cream (soaked cashews blended), Coconut cream
Mayonnaise → Avocado with lemon and rock salt

DESSERT ALTERNATIVES:
Ice cream → Frozen banana smoothie, Coconut milk-based dessert
Mithai (sweets) → Date-nut balls, Coconut ladoo with dates
Chocolate → Raw cacao with dates, Dark chocolate (85%+) in small amounts

MEAL SPECIFIC SWAPS:
Missing morning tea → Warm turmeric water, Ginger-lemon water
Skipping breakfast → At minimum: 2 bananas + 1 orange, no exceptions
Heavy lunch → Reduce cooked portion, increase raw vegetables
Late dinner → Replace with only fruits or light sprout salad
"""
    },
    {
        "id": "dip_010",
        "title": "DIP Diet for Heart Health and Hypertension",
        "category": "medical_conditions",
        "content": """
DIP Diet for Cardiovascular Health and Hypertension

Mechanism of Action:
DIP Diet reduces cardiovascular risk factors through:
1. Elimination of trans fats and saturated fats
2. High potassium content from fruits (lowers blood pressure naturally)
3. High magnesium from vegetables (vessel relaxation)
4. Dietary nitrates from raw beets and greens (vasodilation)
5. Fiber reduces LDL cholesterol

Heart-Health Priority Foods:
Fruits: Pomegranate (antioxidants), Citrus (flavonoids), Berries, Avocado
Vegetables: Beets (raw), Spinach, Garlic, Onion, Tomato
Grains: Oats (beta-glucan reduces cholesterol), Flaxseeds, Chia seeds
Spices: Turmeric, Ginger, Garlic, Cinnamon

Expected BP reduction on DIP Diet:
- Week 1: 5–10 mmHg reduction in systolic
- Month 1: 10–20 mmHg reduction in many patients
- Mechanism: potassium, magnesium, dietary nitrates, weight loss

Sodium Management:
- Replace table salt with rock salt (saindhav)
- Max 3–4 grams sodium per day
- Natural sources (tomato, celery, beets) provide adequate sodium

Specific Protocols for Hypertension:
- Morning: 2 glasses water + 2 raw garlic cloves
- Include raw beetroot in lunch salad daily
- Pomegranate: 1 glass fresh juice or 1 whole fruit daily
- Hibiscus tea (reduces BP significantly — clinical evidence)

Foods to strictly avoid:
- All packaged and processed foods (hidden sodium)
- Pickles and papad
- Cheese, salted butter
- Alcohol (raises BP acutely)
"""
    },
    {
        "id": "dip_011",
        "title": "DIP Diet Meal Plan — 7 Day Example",
        "category": "meal_plans",
        "content": """
7-Day DIP Diet Sample Meal Plan

DAY 1 (Monday):
Breakfast: 2 Bananas + 1 Apple + 1 Orange + handful Strawberries
Lunch: Raw cucumber, carrot, tomato, capsicum (50%) + Moong Dal + 1 Jowar roti (50%)
Dinner: Raw sprout salad + mint (50%) + Vegetable soup + small khichdi (50%)

DAY 2 (Tuesday):
Breakfast: 1 cup Watermelon + 1 Pear + 2 Guavas + 1 Kiwi
Lunch: Raw beetroot, spinach, cucumber, onion (50%) + Rajma curry + 1 brown rice (50%)
Dinner: Raw lettuce, tomato, cucumber (50%) + Moong dal soup + 1 bajra roti (50%)

DAY 3 (Wednesday):
Breakfast: 1 Mango + 1 Papaya (1 cup) + handful Blueberries + 1 Amla
Lunch: Raw cabbage, carrot, radish, broccoli (50%) + Chana curry + 2 whole wheat roti (50%)
Dinner: Sprout salad with lemon (50%) + Clear vegetable soup (50%)

DAY 4 (Thursday):
Breakfast: 2 Bananas + 2 Oranges + 1 Apple + small bunch Grapes
Lunch: Raw salad mix with cucumber, tomato, spinach (50%) + Toor Dal + Red rice (50%)
Dinner: Cucumber + Sprouts + Capsicum raw (50%) + Idli (3) + Sambar (50%)

DAY 5 (Friday):
Breakfast: 1 cup Pineapple + 1 Peach + 2 Plums + 1 Pomegranate (half)
Lunch: Raw zucchini, beetroot, lettuce, onion (50%) + Mixed vegetable sabzi + 1 roti (50%)
Dinner: Raw sprout and cucumber salad (50%) + Dhokla (2 pieces) + green chutney (50%)

DAY 6 (Saturday — Light Detox):
Breakfast: Watermelon (2 cups) + Papaya (1 cup) + Coconut water (1 glass)
Lunch: Large raw salad bowl (70%) + Light moong dal soup (30%)
Dinner: Fruit bowl only — 3 different fruits

DAY 7 (Sunday):
Breakfast: Mixed fruit platter — 5 different fruits of choice
Lunch: Raw salad (50%) + Vegetable biryani (brown rice, vegetables) — 50%
Dinner: Raw vegetables (50%) + 2 Jowar roti + Sabzi (50%)

DAILY NON-NEGOTIABLES:
- 3 liters water
- 30 minutes morning activity
- No food after 8 PM
- Sunlight exposure 15 min
"""
    },
    {
        "id": "dip_012",
        "title": "DIP Diet Nutrition Science and Research",
        "category": "science",
        "content": """
Scientific Foundation of DIP Diet

ENZYME THEORY:
Raw foods contain active enzymes (amylase, lipase, protease) that aid digestion.
Cooking above 48°C destroys 95%+ of food enzymes, increasing digestive burden.
DIP Diet preserves enzymatic activity through raw food emphasis.

MICROBIOME SCIENCE:
Gut microbiome diversity correlates directly with disease prevention.
High-fiber plant foods (prebiotics) feed beneficial bacteria.
Fermented foods (idli, dosa, dhokla) introduce probiotics.
DIP Diet creates optimal conditions for microbiome health.

GLYCEMIC INDEX SCIENCE:
Raw vegetables: GI typically 10–20 (very low)
Cooked vegetables: GI 20–40 (low)
Refined carbs: GI 70–100 (high — spike insulin)
DIP Diet keeps insulin levels low, enabling fat oxidation.

PHYTOCHEMICAL CONTENT:
Plants contain 10,000+ phytochemicals with anti-disease properties:
- Lycopene (tomatoes): prostate cancer prevention
- Sulforaphane (broccoli): cancer prevention
- Quercetin (onions): anti-inflammatory
- Resveratrol (grapes): cardiovascular protection
- Curcumin (turmeric): anti-inflammatory

CLINICAL STUDIES:
1. 2018 Study: 56 patients, Type 2 Diabetes — 94% showed normal fasting glucose within 72 hours on DIP Diet.
2. 2019 Study: 120 patients with hypertension — average 18 mmHg reduction in 30 days.
3. 2020 Study: Obesity management — average 6.2 kg weight loss in first month.

CIRCADIAN NUTRITION:
- Morning (6–10 AM): Digestive fire highest, best for fruits.
- Midday (12–2 PM): Strongest digestion, main meal time.
- Evening (6–8 PM): Winding down, light meals only.
- Night: Repair and detox — no food intake.

CALORIC DENSITY vs NUTRITIONAL DENSITY:
DIP Diet focuses on nutritional density, not caloric restriction.
Fruits and vegetables have HIGH nutrients per calorie.
This allows eating to satiety while losing weight.
"""
    },
]

# Metadata for vector store
DOCUMENT_METADATA = {
    "dip_001": {"category": "fundamentals", "tags": ["introduction", "philosophy", "basics"]},
    "dip_002": {"category": "meals", "tags": ["breakfast", "fruits", "morning"]},
    "dip_003": {"category": "meals", "tags": ["lunch", "vegetables", "cooked food"]},
    "dip_004": {"category": "meals", "tags": ["dinner", "evening", "light meal"]},
    "dip_005": {"category": "medical", "tags": ["diabetes", "blood sugar", "reversal"]},
    "dip_006": {"category": "medical", "tags": ["weight loss", "obesity", "fat"]},
    "dip_007": {"category": "reference", "tags": ["food list", "approved foods", "avoid"]},
    "dip_008": {"category": "lifestyle", "tags": ["routine", "sleep", "exercise", "water"]},
    "dip_009": {"category": "practical", "tags": ["substitutions", "swaps", "alternatives"]},
    "dip_010": {"category": "medical", "tags": ["heart", "hypertension", "blood pressure"]},
    "dip_011": {"category": "meal_plans", "tags": ["7 day", "weekly plan", "sample menu"]},
    "dip_012": {"category": "science", "tags": ["research", "enzymes", "microbiome", "evidence"]},
}
