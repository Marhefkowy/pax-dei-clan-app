-- Usunięcie starej tabeli inventory i utworzenie nowej z priorytetem sortowania
DROP TABLE IF EXISTS inventory;

CREATE TABLE inventory (
    item_name TEXT PRIMARY KEY,
    quantity INTEGER DEFAULT 0,
    category TEXT NOT NULL,
    sort_order INTEGER DEFAULT 999
);

ALTER TABLE inventory DISABLE ROW LEVEL SECURITY;

-- Wstawienie przedmiotów z uwzględnieniem T3/T4 dla broni i narzędzi
INSERT INTO inventory (item_name, quantity, category, sort_order) VALUES
    -- 1. Bronie Bojowe (Wyłącznie T3 i T4)
    ('Steel Broadsword', 2, '⚔️ 1. Bronie Bojowe (T3-T4)', 10),
    ('Steel Greatsword', 1, '⚔️ 1. Bronie Bojowe (T3-T4)', 11),
    ('Steel Mace', 3, '⚔️ 1. Bronie Bojowe (T3-T4)', 12),
    ('Steel Battleaxe', 2, '⚔️ 1. Bronie Bojowe (T3-T4)', 13),
    ('Steel Handspear', 4, '⚔️ 1. Bronie Bojowe (T3-T4)', 14),
    ('Steel Heater Shield', 3, '⚔️ 1. Bronie Bojowe (T3-T4)', 15),
    ('Arduinna''s Recurve Bow', 1, '⚔️ 1. Bronie Bojowe (T3-T4)', 16),
    ('Wrought Iron Broadsword', 5, '⚔️ 1. Bronie Bojowe (T3-T4)', 20),
    ('Wrought Iron Battleaxe', 4, '⚔️ 1. Bronie Bojowe (T3-T4)', 21),
    ('Wrought Iron Heater Shield', 6, '⚔️ 1. Bronie Bojowe (T3-T4)', 22),
    ('Iron Broadsword', 10, '⚔️ 1. Bronie Bojowe (T3-T4)', 30),
    ('Iron Mace', 8, '⚔️ 1. Bronie Bojowe (T3-T4)', 31),
    ('Iron Battleaxe', 6, '⚔️ 1. Bronie Bojowe (T3-T4)', 32),
    ('Iron Heater Shield', 12, '⚔️ 1. Bronie Bojowe (T3-T4)', 33),

    -- 2. Narzędzia Zbierackie (Wyłącznie T3 i T4)
    ('Steel Chopping Axe', 5, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 50),
    ('Steel Pickaxe', 4, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 51),
    ('Steel Skinning Knife', 3, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 52),
    ('Wrought Iron Chopping Axe', 8, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 60),
    ('Wrought Iron Pickaxe', 7, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 61),
    ('Wrought Iron Skinning Knife', 6, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 62),
    ('Iron Chopping Axe', 15, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 70),
    ('Iron Pickaxe', 12, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 71),
    ('Iron Skinning Knife', 10, '⛏️ 2. Narzędzia Zbierackie (T3-T4)', 72),

    -- 3. Pancerze Bojowe
    ('Steel Heavy Armor Set', 1, '🛡️ 3. Pancerze Bojowe (Heavy/Medium/Light)', 100),
    ('Wrought Iron Heavy Armor Set', 3, '🛡️ 3. Pancerze Bojowe (Heavy/Medium/Light)', 110),
    ('Reinforced Leather Set', 4, '🛡️ 3. Pancerze Bojowe (Heavy/Medium/Light)', 120),
    ('Iron Heavy Armor Set', 6, '🛡️ 3. Pancerze Bojowe (Heavy/Medium/Light)', 130),

    -- 4. Metale i Elementy Rzemieślnicze
    ('Fine Steel Axe Handle', 10, '🔩 4. Metale i Elementy Rzemieślnicze', 200),
    ('Steel Ingot', 40, '🔩 4. Metale i Elementy Rzemieślnicze', 201),
    ('Steel Sheet', 25, '🔩 4. Metale i Elementy Rzemieślnicze', 202),
    ('Wrought Iron Ingot', 75, '🔩 4. Metale i Elementy Rzemieślnicze', 210),
    ('Wrought Iron Nails', 250, '🔩 4. Metale i Elementy Rzemieślnicze', 211),
    ('Fine Axe Handle', 30, '🔩 4. Metale i Elementy Rzemieślnicze', 220),
    ('Iron Ingot', 180, '🔩 4. Metale i Elementy Rzemieślnicze', 221),
    ('Bronze Ingot', 220, '🔩 4. Metale i Elementy Rzemieślnicze', 230),
    ('Bronze Nails', 600, '🔩 4. Metale i Elementy Rzemieślnicze', 231),
    ('Axe Handle', 50, '🔩 4. Metale i Elementy Rzemieślnicze', 240),
    ('Pure Iron Ore', 350, '🔩 4. Metale i Elementy Rzemieślnicze', 250),
    ('Iron Ore', 800, '🔩 4. Metale i Elementy Rzemieślnicze', 251),
    ('Charcoal', 1500, '🔩 4. Metale i Elementy Rzemieślnicze', 260),

    -- 8. Inne
    ('Amber Adorned Amulet', 2, '📦 8. Inne (Biżuteria, Odzież Ozdobna, Budownictwo)', 500),
    ('Simple Tunic', 5, '📦 8. Inne (Biżuteria, Odzież Ozdobna, Budownictwo)', 510),
    ('Shaped Stone Block', 120, '📦 8. Inne (Biżuteria, Odzież Ozdobna, Budownictwo)', 520);
