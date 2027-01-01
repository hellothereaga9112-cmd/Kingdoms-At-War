import pygame
import random
import math
import sys
import array
import os
import json
import time

# ============================================================
# KINGDOMS AT WAR - UPDATE 5.1
# Named Soldiers, Army Tab, Injuries, Battle Marks + Kingdom Wars
# Designed for Pydroid 3 / Android touchscreens.
# ============================================================

pygame.init()

LOGICAL_W, LOGICAL_H = 960, 600
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
SCREEN_W, SCREEN_H = screen.get_size()
canvas = pygame.Surface((LOGICAL_W, LOGICAL_H))
clock = pygame.time.Clock()
pygame.display.set_caption("Kingdoms at War")

# Render the 960x600 game layout across the entire Android display.
SCALE_X = SCREEN_W / LOGICAL_W
SCALE_Y = SCREEN_H / LOGICAL_H
DRAW_W, DRAW_H = SCREEN_W, SCREEN_H
OFFSET_X = 0
OFFSET_Y = 0

FONT = pygame.font.SysFont("arial", 19, bold=True)
SMALL = pygame.font.SysFont("arial", 14, bold=True)
TINY = pygame.font.SysFont("arial", 11, bold=True)
TITLE = pygame.font.SysFont("arial", 32, bold=True)

COLORS = {
    "bg": (48, 57, 43), "panel": (39, 39, 32), "panel2": (67, 59, 43),
    "gold": (220, 181, 100), "white": (241, 236, 218),
    "green": (75, 135, 67), "red": (166, 62, 49),
    "blue": (67, 112, 166), "grey": (125, 125, 113),
    "road": (126, 105, 75), "grass": (91, 119, 67),
    "darkgrass": (65, 91, 54), "water": (53, 91, 119),
    "player": (80, 130, 215), "enemy": (205, 80, 65)
}

VERSION = "0.7.7.2"
state = "MENU"
game_started = False
settings = {"sound": True, "autosave": True, "autosave_interval": 60,
            "graphics": "HIGH", "smooth": False, "fps": 60,
            "blood_fade": 360, "print_fade": 180, "drop_fade": 600, "corpse_fade": 90,
            "weather": "Auto", "effects": "CLEAN", "overlay": "DEPLOY", "sfx_vol": 100, "field_cap": 160}
# Secret mod menu: unlocked by tapping the version label in Settings.
mods = {"unlocked": False, "active": False, "modded": False,
        "free": False, "god": False, "win": False}
message = "Welcome to Valoria."
message_timer = 4.0

# -------------------- KINGDOM ECONOMY -----------------------

year = 1
population = 40
population_cap = 45
troop_capacity = 30
training_cap = 1
rack_capacity = 180
resources = {"Gold": 250, "Wood": 180, "Stone": 120, "Food": 220,
             "Iron Ore": 65, "Copper": 30, "Tin": 20, "Leather": 35,
             "Charcoal": 30, "Refined Iron": 0, "High-Carbon Steel": 0,
             "Mono-Steel": 0}

# -------------------- BUILDINGS -----------------------------
# cat: dropdown category   cost: construction cost   time: seconds to build
# max: highest upgrade level   limit: optional maximum number of this building

BUILDINGS = {
    "Hospital": {"cat": "Administration", "cost": {"Wood": 70, "Stone": 60, "Gold": 50},
                 "time": 20, "max": 8, "desc": "Heals wounded soldiers faster. +2 healing per level."},
    "Tavern": {"cat": "Administration", "cost": {"Wood": 60, "Gold": 40},
               "time": 14, "max": 8, "desc": "Soldiers and townsfolk relax. -4 unrest per level."},
    "Trade Post": {"cat": "Administration", "cost": {"Wood": 55, "Stone": 20, "Gold": 50},
                   "time": 16, "max": 8, "desc": "Caravan stop. +10% territory rent per level."},
    "House": {"cat": "Residential", "cost": {"Wood": 35, "Stone": 10},
              "time": 10, "max": 8, "desc": "Homes for your people. +10 population cap per level."},
    "Manor": {"cat": "Residential", "cost": {"Wood": 90, "Stone": 70, "Gold": 60},
              "time": 26, "max": 8, "desc": "Noble residence. +25 population cap per level."},
    "Farm": {"cat": "Agriculture", "cost": {"Wood": 30, "Gold": 15},
             "time": 10, "max": 8, "desc": "Produces food over time. +4 food per cycle per level."},
    "Granary": {"cat": "Agriculture", "cost": {"Wood": 60, "Stone": 20},
                "time": 16, "max": 8, "desc": "Stores and preserves grain. +3 food per cycle per level."},
    "Lumber Camp": {"cat": "Agriculture", "cost": {"Wood": 40, "Gold": 20},
                    "time": 12, "max": 8, "desc": "Loggers fell timber. +5 wood and +1 charcoal per cycle per level."},
    "Mine": {"cat": "Agriculture", "cost": {"Wood": 60, "Stone": 20, "Gold": 40},
             "time": 18, "max": 8, "desc": "Digs stone, iron ore and copper. +3 stone, +2 iron ore, +1 copper per level."},
    "Training Grounds": {"cat": "Military", "cost": {"Wood": 80, "Stone": 40, "Gold": 60},
                         "time": 22, "max": 8,
                         "desc": "Instructors drill your troops slowly: one soldier per level is promoted each cycle "
                                 "(up to your training cap) and idle soldiers learn +20% faster."},
    "Recruiting Office": {"cat": "Military", "cost": {"Wood": 70, "Stone": 30, "Gold": 80},
                          "time": 20, "max": 8,
                          "desc": "Set a target in the Recruit tab and clerks hire soldiers to keep that many, "
                                  "replacing losses. Faster each level."},
    "Command Post": {"cat": "Military", "cost": {"Wood": 70, "Stone": 40, "Gold": 90},
                     "time": 22, "max": 8,
                     "desc": "Keeps the headcount you set for each guard post and legion topped up from the reserve."},
    "Barracks": {"cat": "Military", "cost": {"Wood": 55, "Stone": 35},
                 "time": 18, "max": 8, "desc": "Enables Infantry and Spearmen. +30 troop capacity per level."},
    "Stables": {"cat": "Military", "cost": {"Wood": 70, "Stone": 40, "Gold": 40},
                "time": 22, "max": 1, "desc": "Enables Cavalry recruitment."},
    "Archery Range": {"cat": "Military", "cost": {"Wood": 60, "Gold": 30},
                      "time": 16, "max": 1, "desc": "Enables Archer recruitment."},
    "Muster Yard": {"cat": "Military", "cost": {"Wood": 50, "Stone": 20, "Gold": 20},
                    "time": 14, "max": 8, "limit": 1,
                    "desc": "Drill ground. Trains soldiers up to Rank 2 (Footman)."},
    "Town Garrison": {"cat": "Military", "cost": {"Wood": 70, "Stone": 70, "Gold": 60},
                      "time": 24, "max": 8, "limit": 1,
                      "desc": "Pike and archery drills. Trains up to Rank 4 (Corporal)."},
    "Royal Drill Hall": {"cat": "Military", "cost": {"Stone": 140, "Wood": 80, "Gold": 180},
                         "time": 40, "max": 1, "limit": 1,
                         "desc": "Vaulted parade hall. Trains up to Rank 5 (Sergeant)."},
    "Workshop": {"cat": "Industry", "cost": {"Wood": 45, "Stone": 25},
                 "time": 14, "max": 1, "desc": "General crafting hall. Produces stone."},
    "Blacksmith": {"cat": "Industry", "cost": {"Wood": 40, "Stone": 30, "Iron Ore": 10},
                   "time": 18, "max": 1, "desc": "Forges Tier 2 iron equipment."},
    "Armory": {"cat": "Industry", "cost": {"Wood": 50, "Stone": 45},
               "time": 18, "max": 8, "desc": "Stores equipment. +120 rack space per level."},
    "Bronze Foundry": {"cat": "Industry", "cost": {"Wood": 45, "Stone": 35},
                       "time": 16, "max": 1, "desc": "Casts bronze gear. Produces copper and tin."},
    "Fletcher": {"cat": "Industry", "cost": {"Wood": 35, "Gold": 20},
                 "time": 12, "max": 1, "desc": "Makes simple bows."},
    "Bloomery": {"cat": "Industry", "cost": {"Wood": 50, "Stone": 40},
                 "time": 18, "max": 1, "desc": "Smelts iron ore into refined iron."},
    "Pattern Forge": {"cat": "Industry", "cost": {"Stone": 65, "Iron Ore": 20, "Charcoal": 25},
                      "time": 24, "max": 1, "desc": "Forges Tier 3 pattern-welded gear."},
    "Finery Forge": {"cat": "Industry", "cost": {"Stone": 80, "Iron Ore": 25, "Charcoal": 30},
                     "time": 28, "max": 1, "desc": "Turns refined iron into high-carbon steel."},
    "Bowyer Guild": {"cat": "Industry", "cost": {"Wood": 60, "Gold": 35},
                     "time": 20, "max": 1, "desc": "Crafts longbows and crossbows."},
    "Blast Furnace": {"cat": "Industry", "cost": {"Stone": 100, "Iron Ore": 40, "Charcoal": 50},
                      "time": 32, "max": 1, "desc": "Produces mono-steel from steel stock."},
    "Master Armory": {"cat": "Industry", "cost": {"Stone": 120, "Mono-Steel": 10, "Gold": 200},
                      "time": 45, "max": 2, "desc": "Tier 5 plate and spring-steel gear. +200 rack space."},
    "Watchtower": {"cat": "Defense", "cost": {"Wood": 40, "Stone": 30},
                   "time": 14, "max": 8, "desc": "Raises troop morale. +3% army toughness per level."},
    "Walls": {"cat": "Defense", "cost": {"Stone": 60},
              "time": 18, "max": 8, "desc": "Stone walls. +3% army toughness per level."},
    "Gatehouse": {"cat": "Defense", "cost": {"Wood": 40, "Stone": 70},
                  "time": 22, "max": 8, "limit": 2,
                  "desc": "Fortified gate. +3% army toughness per level."},
    "Cottage": {"cat": "Residential", "cost": {"Wood": 20},
                "time": 6, "max": 8, "desc": "A small cheap home. +5 population cap per level."},
    "Townhouse": {"cat": "Residential", "cost": {"Wood": 55, "Stone": 35, "Gold": 20},
                  "time": 16, "max": 8, "desc": "Tall family houses. +15 population cap and +1 gold per cycle per level."},
    "Fishing Hut": {"cat": "Agriculture", "cost": {"Wood": 25, "Gold": 10},
                    "time": 8, "max": 8, "desc": "Nets and boats. +4 food per cycle per level."},
    "Orchard": {"cat": "Agriculture", "cost": {"Wood": 35, "Gold": 20},
                "time": 12, "max": 8, "desc": "Fruit trees. +3 food and +1 gold per cycle per level."},
    "Windmill": {"cat": "Agriculture", "cost": {"Wood": 70, "Stone": 30, "Gold": 30},
                 "time": 18, "max": 8, "desc": "Grinds grain. +2 food per level and 15% more food from Farms per level."},
    "Hunting Lodge": {"cat": "Agriculture", "cost": {"Wood": 40, "Gold": 15},
                      "time": 10, "max": 8, "desc": "Hunters bring game. +2 food and +2 leather per cycle per level."},
    "Tannery": {"cat": "Industry", "cost": {"Wood": 40, "Stone": 15},
                "time": 12, "max": 8, "desc": "Cures hides. +3 leather per cycle per level."},
    "Charcoal Kiln": {"cat": "Industry", "cost": {"Wood": 35, "Stone": 20},
                      "time": 12, "max": 8, "desc": "Burns wood slowly. +4 charcoal per cycle per level."},
    "Carpenter": {"cat": "Industry", "cost": {"Wood": 30, "Stone": 10},
                  "time": 10, "max": 8, "desc": "Saws planks. +4 wood per cycle per level."},
    "Stonemason": {"cat": "Industry", "cost": {"Wood": 35, "Stone": 20},
                   "time": 12, "max": 8, "desc": "Cuts blocks. +4 stone per cycle per level."},
    "Weaver": {"cat": "Industry", "cost": {"Wood": 40, "Gold": 25},
               "time": 12, "max": 8, "desc": "Cloth for sale. +3 gold per cycle per level."},
    "Armorer": {"cat": "Industry", "cost": {"Wood": 45, "Stone": 40, "Gold": 40},
                "time": 20, "max": 8, "desc": "Skilled hands in the armory. Crafting is 10% faster and 5% cheaper per level."},
    "Quartermaster": {"cat": "Military", "cost": {"Wood": 55, "Stone": 25, "Gold": 50},
                      "time": 16, "max": 8, "desc": "Stores and counts supplies. Army upkeep is 15% lower per level."},
    "Town Hall": {"cat": "Administration", "cost": {"Wood": 100, "Stone": 80, "Gold": 100},
                  "time": 35, "max": 8, "limit": 1,
                  "desc": "Seat of government. +2 gold per cycle, +10 troop cap, faster building."},
    "Market": {"cat": "Administration", "cost": {"Wood": 60, "Gold": 40},
               "time": 16, "max": 8, "desc": "Local trade. +3 gold per cycle per level."}
}
BUILD_COSTS = {k: v["cost"] for k, v in BUILDINGS.items()}
CATEGORIES = ["Residential", "Agriculture", "Military", "Industry",
              "Defense", "Administration"]
CAT_SHORT = {"Residential": "Home", "Agriculture": "Farm", "Military": "Army",
             "Industry": "Craft", "Defense": "Guard", "Administration": "Admin"}

buildings = {k: 0 for k in BUILDINGS}
blevels = {k: 0 for k in BUILDINGS}

# Settlement is a real tile map. Each tile is None or a building dictionary.
SET_W, SET_H = 12, 8
settlement = [[None for _ in range(SET_W)] for _ in range(SET_H)]
TILE_GX, TILE_GY = 28, 112
TILE_PX, TILE_PY = 64, 53
TILE_W, TILE_H = 56, 47
roads = set()
commander_pos = [5.0, 4.0]
commander_target = [5.0, 4.0]

# Tile selection / dropdown state.
sel_tile = None
dd_cat = 0
dd_scroll = 0
demolish_confirm = False

def make_tile(kind, done=True):
    t = BUILDINGS.get(kind, {}).get("time", 0)
    return {"kind": kind, "level": 1, "condition": 100,
            "build_left": 0.0 if done else float(t), "build_total": float(t),
            "upgrade_left": 0.0, "upgrade_total": 0.0}

# Initial settlement layout.
initial_buildings = [
    ("Keep", 5, 3), ("House", 3, 2), ("House", 7, 2),
    ("Farm", 2, 5), ("Barracks", 8, 5), ("Workshop", 4, 6),
    ("Armory", 6, 5)
]
for kind, x, y in initial_buildings:
    settlement[y][x] = make_tile(kind, True)
for x in range(2, 10):
    roads.add((x, 4))
for y in range(2, 7):
    roads.add((5, y))

# -------------------- MILITARY ------------------------------

army = {"Infantry": 12, "Archers": 4, "Spearmen": 4, "Cavalry": 0}
commander = {"name": "Lord Aldric", "level": 1, "xp": 0, "style": "Counter-Puncher"}
selected_strategy = "SHIELD WALL"
strategies = ["SHIELD WALL", "SPEAR HEDGE", "FLANKING",
              "ARCHER LINE", "RESERVE", "RETREAT"]
strategy_info = {
    "SHIELD WALL": "Infantry and spearmen +20% toughness",
    "SPEAR HEDGE": "Spearmen +25% damage, +10% toughness",
    "FLANKING": "Cavalry +30% damage",
    "ARCHER LINE": "Archers +25% damage",
    "RESERVE": "30% of infantry join the fight late",
    "RETREAT": "Weak attack; withdraw after light losses"
}

UNIT_ORDER = ["Infantry", "Spearmen", "Archers", "Cavalry"]

# Rank table: (title, Skill 1-10, Discipline 1-10).
RANKS = [("Town / Peasant Militia", 1, 1), ("Recruit / Levy", 2, 2),
         ("Footman / Yeoman", 3, 3), ("Trained Soldier / Pikeman", 4, 5),
         ("Corporal / Vanguard", 6, 4), ("Sergeant / Man-at-Arms", 6, 6),
         ("Veteran Retainer / Huscarl", 8, 7), ("Household Knight / Captain", 9, 9),
         ("Champion / Royal Guard", 10, 10)]
RANK_SHORT = ["Militia", "Levy", "Footman", "Pikeman", "Corporal",
              "Sergeant", "Huscarl", "Knight", "Champion"]
# Skill tables (index = level - 1).
SKILL_CRIT = [0, .02, .05, .08, .12, .16, .22, .28, .35, .45]
SKILL_PARRY = [0, .04, .08, .12, .17, .23, .30, .38, .46, .55]
SKILL_SCATTER = [24, 20, 14, 11, 8, 6, 4, 2.5, 1.2, 0.5]
SKILL_RELOAD = [1.6, 1.45, 1.3, 1.15, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5]
# Discipline tables (index = level - 1). None = never routs.
DISC_STAMINA = [0, .05, .10, .15, .20, .25, .32, .38, .44, .50]
DISC_BREAK = [.15, .22, .30, .38, .45, .52, .60, .70, .85, None]
DISC_DELAY = [4.5, 3.5, 2.5, 2.0, 1.5, 1.0, 0.5, 0.1, 0.05, 0.0]
# Chance per battle for a survivor to rank up (before kills and result modifiers).
PROMO_BASE = [0.35, 0.12, 0.10, 0.16, 0.12, 0.09, 0.05, 0.025, 0.0]

# ranks[type][r] = number of soldiers of that type at Rank r.
ranks = {k: [0] * 9 for k in army}
for _k in army:
    ranks[_k][1] = army[_k]

# Recruitment: (gold, food) cost, building required, description.
RECRUIT = {
    "Infantry": {"cost": (15, 10), "needs": "Barracks",
                 "tag": "Close combat",
                 "desc": "Main frontline troops. Balanced attack and defense."},
    "Archers": {"cost": (20, 10), "needs": "Archery Range",
                "tag": "Ranged combat",
                "desc": "Ranged units that shoot from a distance."},
    "Spearmen": {"cost": (18, 12), "needs": "Barracks",
                 "tag": "Defensive combat",
                 "desc": "Defensive infantry and anti-cavalry specialists."},
    "Cavalry": {"cost": (40, 25), "needs": "Stables",
                "tag": "Mounted combat",
                "desc": "Fast units used for flanking and pursuit."}
}

# Battlefield stats per soldier type.
UNIT_STATS = {
    "Infantry": {"hp": 100, "dmg": 11, "range": 15, "speed": 38, "cd": 0.9, "r": 6},
    "Spearmen": {"hp": 110, "dmg": 9, "range": 26, "speed": 28, "cd": 1.0, "r": 6},
    "Archers": {"hp": 60, "dmg": 8, "range": 190, "speed": 30, "cd": 1.5, "r": 5},
    "Cavalry": {"hp": 150, "dmg": 18, "range": 17, "speed": 95, "cd": 1.0, "r": 8},
    "Commander": {"hp": 200, "dmg": 14, "range": 17, "speed": 60, "cd": 1.0, "r": 8},
    "Bearer": {"hp": 90, "dmg": 5, "range": 15, "speed": 55, "cd": 1.2, "r": 5},
    "Musician": {"hp": 70, "dmg": 4, "range": 15, "speed": 55, "cd": 1.2, "r": 5}
}

# -------------------- TECHNOLOGY ---------------------------

tech_tier = 0
tech_names = [
    "Stone / Copper", "Tin-Bronze", "Forged Iron",
    "Pattern-Welded / Crucible", "Folded / Differential",
    "Spring Mono-Steel"
]
# 0.5.9 doctrine tree: five strands, four linear nodes each. Effects apply to your own troops.
doctrine = set()
res_view = "METAL"
DOCTRINE = [
    ("Weapons", [
        ("blunt", "Blunt Weapons", "Maces and flails: your blows ignore 25% more armour.", {"Gold": 150, "Iron Ore": 20}),
        ("throw", "Throwables", "Infantry and spearmen hurl javelins at foes 50-110 px away.", {"Gold": 200, "Wood": 40}),
        ("pole", "Pole Arms", "Spearmen: +14 reach and +10% damage.", {"Gold": 300, "Refined Iron": 10}),
        ("great", "Great Weapons", "Infantry: +12% damage and more crits.", {"Gold": 450, "High-Carbon Steel": 10})]),
    ("Armor", [
        ("chain", "Chainmail", "All troops take 4% less damage.", {"Gold": 150, "Iron Ore": 25}),
        ("plate", "Plate Armour", "A further 5% damage reduction.", {"Gold": 320, "Refined Iron": 15}),
        ("angled", "Angled Plates", "Arrows glance off: 12% less arrow damage.", {"Gold": 400, "High-Carbon Steel": 8}),
        ("tower", "Reinforced Shields", "Infantry and spearmen take 7% less melee damage.", {"Gold": 500, "Mono-Steel": 5})]),
    ("Training", [
        ("parry", "Parry Training", "+6% parry chance for every soldier.", {"Gold": 140, "Food": 60}),
        ("longbow", "Longbow Draw", "Archers shoot 15% further.", {"Gold": 220, "Wood": 60}),
        ("drill", "Drill", "Squads obey orders 15% faster.", {"Gold": 320, "Food": 100}),
        ("rider", "Veteran Riders", "Cavalry: +10% health and damage.", {"Gold": 450, "Leather": 40})]),
    ("Formations & Tactics", [
        ("frontarch", "Front Archers", "Archers deploy ahead of the line and fall back as the foe closes.", {"Gold": 180, "Wood": 40}),
        ("lock", "Shield Locking", "Shield wall cuts damage a further 10%.", {"Gold": 260, "Wood": 50}),
        ("horns", "Signal Horns", "Orders reach squads 30% faster.", {"Gold": 340, "Copper": 20}),
        ("combined", "Combined Arms", "Infantry behind spearmen hit 12% harder.", {"Gold": 480, "Food": 120})]),
    ("Commander", [
        ("survive", "Survival Tactics", "Badly hurt soldiers step behind the line but keep fighting.", {"Gold": 160, "Food": 60}),
        ("medic", "Field Medics", "Medics join your battles and treat wounded soldiers; more fallen survive.", {"Gold": 280, "Leather": 30}),
        ("guard", "Bodyguard", "Elite bodyguards defend your commander (+40% commander health).", {"Gold": 380, "Refined Iron": 10}),
        ("eye", "Veteran's Eye", "Leader banners inspire +12% damage in their squad.", {"Gold": 520, "Food": 120})]),
]
DOC_INDEX = {n[0]: (s[0], i, n) for s in DOCTRINE for i, n in enumerate(s[1])}
def has_doc(k):
    return k in doctrine
def doc_open(k):
    st, i, n = DOC_INDEX[k]
    return i == 0 or DOCTRINE[[s[0] for s in DOCTRINE].index(st)][1][i - 1][0] in doctrine
tech_costs = [
    {"Gold": 0},
    {"Gold": 120, "Copper": 20, "Tin": 10},
    {"Gold": 180, "Iron Ore": 35},
    {"Gold": 260, "Refined Iron": 20, "Charcoal": 25},
    {"Gold": 380, "High-Carbon Steel": 25},
    {"Gold": 550, "Mono-Steel": 20}
]

# -------------------- ARMORY -------------------------------

# Inventory entries are keyed by exact equipment name.
# Each entry stores count, condition total, and quality.
inventory = {}
add_starter_placeholder = True
quality_modes = ["Munition", "Standard", "Masterwork"]
selected_quality = "Munition"
selected_item = None
production_queue = []
repair_queue = []
smelt_queue = []
trade_shipments = []

# name: (slot, tier, workshop, material costs, seconds, metal salvage)
ITEMS = {
    "Bronze Leaf Sword": ("Primary Weapon", 1, "Bronze Foundry",
        {"Copper": 2, "Tin": 1, "Wood": 1}, 8, 1),
    "Bronze Spear": ("Primary Weapon", 1, "Bronze Foundry",
        {"Copper": 1, "Tin": 1, "Wood": 2}, 5, 1),
    "Self-Bow": ("Primary Weapon", 1, "Fletcher",
        {"Wood": 3, "Leather": 1}, 6, 0),
    "Wicker Shield": ("Shield", 1, "Bronze Foundry",
        {"Wood": 3, "Leather": 1}, 5, 0),
    "Bronze Scale Armor": ("Body Armor", 1, "Bronze Foundry",
        {"Copper": 3, "Leather": 1}, 12, 2),
    "Iron Spatha": ("Primary Weapon", 2, "Blacksmith",
        {"Iron Ore": 3, "Wood": 1, "Charcoal": 1}, 12, 2),
    "Iron Spear": ("Primary Weapon", 2, "Blacksmith",
        {"Iron Ore": 2, "Wood": 2, "Charcoal": 1}, 9, 2),
    "Iron Boss Shield": ("Shield", 2, "Blacksmith",
        {"Iron Ore": 1, "Wood": 3}, 9, 1),
    "Early Mail": ("Body Armor", 2, "Blacksmith",
        {"Iron Ore": 4, "Leather": 2, "Charcoal": 1}, 18, 3),
    "Pattern-Welded Broadsword": ("Primary Weapon", 3, "Pattern Forge",
        {"Refined Iron": 4, "Charcoal": 3, "Wood": 1}, 24, 3),
    "Winged Spear": ("Primary Weapon", 3, "Pattern Forge",
        {"Refined Iron": 2, "Wood": 2, "Charcoal": 2}, 18, 2),
    "Mail Hauberk": ("Body Armor", 3, "Pattern Forge",
        {"Refined Iron": 6, "Leather": 2, "Charcoal": 2}, 30, 5),
    "Longbow": ("Primary Weapon", 3, "Bowyer Guild",
        {"Wood": 5, "Leather": 2}, 20, 0),
    "Longsword": ("Primary Weapon", 4, "Finery Forge",
        {"High-Carbon Steel": 4, "Wood": 1, "Leather": 1}, 35, 4),
    "Windlass Crossbow": ("Primary Weapon", 4, "Bowyer Guild",
        {"High-Carbon Steel": 2, "Wood": 4, "Leather": 1}, 32, 2),
    "Brigandine": ("Body Armor", 4, "Finery Forge",
        {"High-Carbon Steel": 5, "Leather": 4}, 38, 5),
    "Heater Shield": ("Shield", 4, "Finery Forge",
        {"High-Carbon Steel": 2, "Wood": 3, "Leather": 1}, 24, 2),
    "Estoc": ("Primary Weapon", 5, "Master Armory",
        {"Mono-Steel": 4, "Wood": 1, "Leather": 1}, 50, 4),
    "Pollaxe": ("Primary Weapon", 5, "Master Armory",
        {"Mono-Steel": 4, "Wood": 2}, 48, 4),
    "Steel Crossbow": ("Primary Weapon", 5, "Master Armory",
        {"Mono-Steel": 3, "Wood": 4, "Leather": 2}, 55, 3),
    "Full Plate": ("Body Armor", 5, "Master Armory",
        {"Mono-Steel": 10, "Leather": 3}, 90, 9),
    "Armet": ("Helmet", 5, "Master Armory",
        {"Mono-Steel": 4, "Leather": 1}, 45, 4),
    "Leather Cap": ("Helmet", 1, "Bronze Foundry",
        {"Leather": 2}, 4, 0),
    "Kettle Helm": ("Helmet", 2, "Blacksmith",
        {"Iron Ore": 2, "Leather": 1, "Charcoal": 1}, 10, 1),
    "Sallet": ("Helmet", 4, "Finery Forge",
        {"High-Carbon Steel": 2, "Leather": 1}, 26, 2)
}

# Visible kit: name -> (slot, gear tier, is_ranged). Tiers drive the look and the stats.
GEAR = {
    "Wooden Spear": ("weapon", 1, False), "Iron Dagger": ("weapon", 1, False),
    "Bronze Leaf Sword": ("weapon", 1, False), "Bronze Spear": ("weapon", 1, False),
    "Iron Spatha": ("weapon", 2, False), "Iron Spear": ("weapon", 2, False),
    "Pattern-Welded Broadsword": ("weapon", 3, False), "Winged Spear": ("weapon", 3, False),
    "Longsword": ("weapon", 4, False), "Estoc": ("weapon", 5, False),
    "Pollaxe": ("weapon", 5, False),
    "Self-Bow": ("weapon", 1, True), "Longbow": ("weapon", 3, True),
    "Windlass Crossbow": ("weapon", 4, True), "Steel Crossbow": ("weapon", 5, True),
    "Padded Armor": ("armor", 1, False), "Bronze Scale Armor": ("armor", 2, False),
    "Early Mail": ("armor", 3, False), "Mail Hauberk": ("armor", 4, False),
    "Brigandine": ("armor", 5, False), "Full Plate": ("armor", 6, False),
    "Leather Cap": ("helm", 1, False), "Kettle Helm": ("helm", 2, False),
    "Sallet": ("helm", 3, False), "Armet": ("helm", 4, False),
    "Wicker Shield": ("shield", 1, False), "Hide Shield": ("shield", 1, False),
    "Iron Boss Shield": ("shield", 2, False), "Heater Shield": ("shield", 3, False)
}

MARKET_ITEMS = [
    ("Wooden Spear", 18, 1), ("Hide Shield", 22, 1),
    ("Padded Armor", 35, 1), ("Iron Dagger", 42, 2),
    ("Iron Spear", 55, 2), ("Early Mail", 110, 2),
    ("Mail Hauberk", 190, 3), ("Windlass Crossbow", 240, 4),
    ("Brigandine", 260, 4), ("Full Plate", 650, 5)
]

# -------------------- WORLD MAP / CAMPAIGN ------------------

MAP_W, MAP_H = 9, 6
CAPITAL = (4, 2)
FACTIONS = ["Kingdom", "Bandits", "Tribes", "Free Folk"]
FACTION_COLORS = {"Kingdom": (166, 62, 49), "Bandits": (176, 120, 45),
                  "Tribes": (130, 85, 150), "Free Folk": (115, 125, 85),
                  "Realm": (67, 112, 166)}
# enemy army shape per faction: shares (inf, spear, archer, cav), rank shift,
# kit-strength shift, tactics penalty, hp, damage, loot multiplier
FACTION_STYLE = {
    "Kingdom": {"mix": (0.45, 0.20, 0.25, 0.10), "rank": 0.0, "kit": 0, "tac": 0,
                "hp": 1.0, "dmg": 1.0, "loot": 1.0, "chief": "Enemy Marshal"},
    "Bandits": {"mix": (0.55, 0.00, 0.40, 0.05), "rank": -0.8, "kit": -10, "tac": 2,
                "hp": 0.9, "dmg": 1.05, "loot": 1.6, "chief": "Bandit Chief"},
    "Tribes": {"mix": (0.55, 0.10, 0.35, 0.00), "rank": 0.2, "kit": -14, "tac": 1,
               "hp": 0.95, "dmg": 1.15, "loot": 1.2, "chief": "Tribal Warlord"},
    "Free Folk": {"mix": (0.45, 0.20, 0.25, 0.10), "rank": -0.3, "kit": -4, "tac": 1,
                  "hp": 1.0, "dmg": 1.0, "loot": 1.0, "chief": "Local Captain"},
}
RES_KEYS = ["Gold", "Food", "Wood", "Stone", "Iron Ore"]

def init_tile(t):
    # Adds the Update 5 fields to a territory (also used to upgrade old saves).
    t.setdefault("faction", "Free Folk")
    t.setdefault("stock", {k: 0.0 for k in RES_KEYS})
    t.setdefault("raid", 0.0)
    t.setdefault("raid_faction", "Bandits")
    t.setdefault("raid_strength", 14)
    t.setdefault("cv_timer", random.uniform(0, 30))
    t.setdefault("res", "Wood")
    t.setdefault("house", "")
    t.setdefault("terrain", random.choice(["plains", "plains", "forest", "hills", "marsh"]))
    t.setdefault("guard_mode", "GARRISON")
    t.setdefault("defending", False)
    t.setdefault("invade", False)
    t.setdefault("raid_house", "Red March")
    t.setdefault("settle", None)
    return t

NAME_A = ["Ash", "Black", "Bright", "Cold", "Crow", "Dun", "East", "Elder", "Fair", "Fen", "Frost", "Gold",
          "Grey", "Hart", "High", "Iron", "King", "Lark", "Long", "Mist", "Moss", "North", "Oak", "Raven",
          "Red", "Rock", "Salt", "Silver", "Stone", "Storm", "Sun", "Thorn", "West", "White", "Wolf", "Wynd"]
NAME_B = ["bridge", "brook", "crest", "dale", "fall", "field", "ford", "gate", "glen", "grove", "haven", "hold",
          "keep", "march", "mere", "moor", "reach", "ridge", "shaw", "stead", "tor", "vale", "watch", "wick", "wood"]

def unique_names(rows, keep=("Valoria",)):
    # Gives every land its own name. Lands that already hold a unique name keep it.
    seen = set(keep)
    pool = [a + b for a in NAME_A for b in NAME_B if a[-1].lower() != b[0]]
    random.shuffle(pool)
    for row in rows:
        for t in row:
            nm = t.get("name", "")
            if nm in keep:
                t["_ok"] = True
            elif nm and not nm.startswith("Land ") and nm not in seen:
                seen.add(nm)
                t["_ok"] = True
    for row in rows:
        for t in row:
            if t.pop("_ok", False):
                continue
            nm = t.get("name", "")
            while pool and pool[-1] in seen:
                pool.pop()
            new = pool.pop() if pool else "%s %d" % (nm, len(seen))
            seen.add(new)
            t["name"] = new
    return rows

def make_territories():
    rows = []
    for yy in range(MAP_H):
        row = []
        for xx in range(MAP_W):
            dist = abs(xx - CAPITAL[0]) + abs(yy - CAPITAL[1])
            st = int(clamp_i(10 + dist * 3.2 + random.randint(-3, 5), 10, 45))
            row.append(init_tile({"owner": 0, "name": f"Land {xx+1}-{yy+1}",
                        "gold": random.randint(10, 35),
                        "food": random.randint(10, 30),
                        "strength": st,
                        "faction": random.choice(["Bandits", "Bandits", "Tribes",
                                                  "Tribes", "Free Folk"]),
                        "res": random.choice(["Wood", "Stone", "Iron Ore"])}))
        rows.append(row)
    cx, cy = CAPITAL
    rows[cy][cx]["owner"] = 1
    rows[cy][cx]["name"] = "Valoria"
    rows[cy][cx]["faction"] = "Realm"
    rows[cy][cx]["strength"] = 5
    for xx, yy in [(0, 0), (1, 0), (8, 0), (7, 1), (0, 5), (8, 5), (7, 5), (1, 5)]:
        t = rows[yy][xx]
        t["owner"] = 2
        t["faction"] = "Kingdom"
        t["house"] = "Red March" if xx <= 1 else "Black Reach"
        t["strength"] = min(48, t["strength"] + 6)
        t["name"] = "Land 0"
    return unique_names(rows)

def clamp_i(v, lo, hi):
    return max(lo, min(hi, v))

territories = make_territories()
selected_tile = (4, 3)

# -------------------- BATTLE STATE --------------------------

WORLD_W, WORLD_H = 3200, 1760          # 0.7.5: four times the area of the old 1600x880 field
FLANK_DY = 560.0                         # how far above or below the centre line flankers ride
BASE_W, BASE_H = 1000, 520
FOX, FOY = (WORLD_W - BASE_W) // 2, (WORLD_H - BASE_H) // 2
START_PUSH = 260.0          # armies start further back (gap of roughly 1100 px)
FIELD = pygame.Rect(0, 104, 960, 368)
DEPLOY_TIME = 6.0
SPEAR_HOLD = 22.0
SIM_DT = 1.0 / 30.0
ARROW_SPEED = 300.0
battle = None
battle_report = None
battle_paused = False
battle_speed = 1
battle_acc = 0.0
cam = {"x": WORLD_W / 2.0, "y": WORLD_H / 2.0, "zoom": 0.7}

# -------------------- UPDATE 5 STATE ------------------------

TAX_LEVELS = [("None", 0.0, 5), ("Low", 0.6, 15), ("Fair", 1.0, 30),
              ("High", 1.6, 60), ("Crushing", 2.4, 90)]   # name, gold mult, unrest target
tax_rate = 2
unrest = 12.0
escort_level = 1
convoys = []
contracts = []
away = []
contract_timer = 0.0
raid_timer = 0.0
price_event = None
price_timer = 40.0
event_log = []
export_flags = set()
ROSTER_READY = False
quota_pick = 0
quota_scroll = 0
quota_dd = False
quota_dd_slot = 0
quota_dd_page = 0

# -------------------- UI HELPERS ----------------------------

buttons = {}
blockers = []

def notify(text, duration=3.0):
    global message, message_timer
    if mute_sim:
        return
    message, message_timer = text, duration

_text_cache = {}

def render_text(text, color, f):
    # Rendering fonts is slow on phones, so every distinct line is rendered once.
    key = (text, color, id(f))
    img = _text_cache.get(key)
    if img is None:
        if len(_text_cache) > 1200:
            _text_cache.clear()
        img = f.render(text, True, color)
        _text_cache[key] = img
    return img

def draw_text(text, x, y, color=None, f=None):
    canvas.blit(render_text(str(text), color or COLORS["white"], f or FONT),
                (int(x), int(y)))

def button(key, label, x, y, w, h, color=None, f=SMALL):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(canvas, color or COLORS["panel2"], rect, border_radius=6)
    pygame.draw.rect(canvas, COLORS["gold"], rect, 2, border_radius=6)
    img = render_text(label, COLORS["white"], f)
    canvas.blit(img, img.get_rect(center=rect.center))
    buttons[key] = rect

def panel(rect, color=None):
    r = pygame.Rect(rect)
    pygame.draw.rect(canvas, color or COLORS["panel"], r, border_radius=8)
    return r

def short_num(n):
    n = int(n)
    if n >= 10000000:
        return "%dM" % (n // 1000000)
    if n >= 100000:
        return "%dk" % (n // 1000)
    return str(n)

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def wrap_text(text, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > width:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        lines.append(cur)
    return lines

def cost_text(cost):
    return ", ".join(f"{v} {k}" for k, v in cost.items())

def screen_to_canvas(pos):
    return (pos[0] / SCALE_X, pos[1] / SCALE_Y)

def touch_to_canvas(event):
    return screen_to_canvas((event.x * SCREEN_W, event.y * SCREEN_H))

def can_pay(cost):
    if mods["free"]:
        return True
    return all(resources.get(k, 0) >= v for k, v in cost.items())

def pay(cost):
    if mods["free"]:
        return
    for k, v in cost.items():
        resources[k] -= v

# -------------------- INVENTORY -----------------------------

def inventory_count():
    return sum(entry["count"] for entry in inventory.values())

def add_item(name, count=1, condition=100, quality="Standard"):
    if count <= 0:
        return
    if name not in inventory:
        inventory[name] = {"count": 0, "condition_total": 0,
                           "quality": quality}
    entry = inventory[name]
    old_total = entry["condition_total"]
    entry["condition_total"] += condition * count
    entry["count"] += count
    entry["quality"] = quality
    return old_total

if add_starter_placeholder:
    add_item("Iron Spear", 8, 100, "Standard")
    add_item("Wicker Shield", 8, 100, "Munition")
    add_item("Padded Armor", 4, 100, "Standard")

def average_condition(name):
    e = inventory.get(name)
    if not e or e["count"] <= 0:
        return 0
    return int(e["condition_total"] / e["count"])

def remove_item(name, count=1):
    e = inventory.get(name)
    if not e or e["count"] < count:
        return False
    avg = average_condition(name)
    e["count"] -= count
    e["condition_total"] -= avg * count
    if e["count"] <= 0:
        del inventory[name]
    return True

def used_capacity():
    # Large armor pieces consume more rack space than small weapons.
    total = 0
    for name, entry in inventory.items():
        slot = ITEMS.get(name, ("", 1, "", {}, 0, 0))[0]
        weight = 3 if slot in ("Body Armor",) else 2 if slot == "Helmet" else 1
        total += entry["count"] * weight
    return total

def tier_unlocked(tier):
    return tier <= tech_tier

def workshop_available(workshop):
    return buildings.get(workshop, 0) > 0

def equipment_available(name):
    if name in ITEMS:
        return ITEMS[name][1] <= tech_tier and workshop_available(ITEMS[name][2])
    return True

# -------------------- CONSTRUCTION --------------------------

def recount():
    # Recompute building totals and every stat that depends on them.
    # Only finished buildings that are not badly damaged are functional.
    global population_cap, rack_capacity, troop_capacity, training_cap
    for k in buildings:
        buildings[k] = 0
        blevels[k] = 0
    for row in settlement:
        for t in row:
            if t and t["build_left"] <= 0 and t["condition"] >= 30 \
                    and t["kind"] in buildings:
                buildings[t["kind"]] += 1
                blevels[t["kind"]] += t["level"]
    population_cap = (25 + 10 * blevels["House"] + 25 * blevels["Manor"]
                      + 5 * blevels["Cottage"] + 15 * blevels["Townhouse"])
    rack_capacity = 60 + 120 * blevels["Armory"] + 200 * blevels["Master Armory"]
    troop_capacity = 30 * blevels["Barracks"] + 10 * blevels["Town Hall"]
    training_cap = (5 if buildings["Royal Drill Hall"] else 4 if buildings["Town Garrison"]
                    else 2 if buildings["Muster Yard"] else 1 if buildings["Barracks"] else 0)

recount()

def count_kind(kind):
    return sum(1 for row in settlement for t in row if t and t["kind"] == kind)

def upgrade_cost(kind, level):
    factor = 0.4 + 0.8 * level
    return {k: max(1, int(v * factor)) for k, v in BUILDINGS[kind]["cost"].items()}

def start_construction(kind, x, y):
    info = BUILDINGS.get(kind)
    if info is None or settlement[y][x] is not None:
        notify("That tile is not available.")
        return False
    if "limit" in info and count_kind(kind) >= info["limit"]:
        notify(f"Only {info['limit']} {kind} allowed.")
        return False
    if not can_pay(info["cost"]):
        notify("Not enough resources: " + cost_text(info["cost"]))
        return False
    pay(info["cost"])
    settlement[y][x] = make_tile(kind, False)
    notify(f"Construction of {kind} has begun.")
    return True

def start_upgrade(x, y):
    t = settlement[y][x]
    if not t or t["kind"] == "Keep":
        return
    info = BUILDINGS[t["kind"]]
    if t["build_left"] > 0 or t["upgrade_left"] > 0:
        notify("This building is already being worked on.")
        return
    if t["level"] >= info["max"]:
        notify(t["kind"] + " is at its maximum level.")
        return
    cost = upgrade_cost(t["kind"], t["level"])
    if not can_pay(cost):
        notify("Upgrade needs: " + cost_text(cost))
        return
    pay(cost)
    t["upgrade_total"] = t["upgrade_left"] = info["time"] * (t["level"] + 1) * 0.8
    notify(f"Upgrading {t['kind']} to level {t['level'] + 1}.")

def repair_building(x, y):
    t = settlement[y][x]
    if not t:
        return
    if t["condition"] >= 100:
        notify("This building is in perfect condition.")
        return
    cost = {"Wood": 10 + 5 * t["level"], "Stone": 10}
    if not can_pay(cost):
        notify("Repair needs: " + cost_text(cost))
        return
    pay(cost)
    t["condition"] = 100
    recount()
    notify(t["kind"] + " repaired.")

def demolish_building(x, y):
    t = settlement[y][x]
    if not t or t["kind"] == "Keep":
        notify("The Keep cannot be demolished.")
        return
    cost = BUILDINGS[t["kind"]]["cost"]
    refund = {}
    for k, v in cost.items():
        amount = int(v * t["level"] * 0.5)
        if amount > 0:
            resources[k] += amount
            refund[k] = amount
    settlement[y][x] = None
    recount()
    notify(f"{t['kind']} demolished. Recovered: " + (cost_text(refund) or "nothing"))

def damage_buildings(count, lo, hi):
    done = [(x, y) for y in range(SET_H) for x in range(SET_W)
            if settlement[y][x] and settlement[y][x]["build_left"] <= 0
            and settlement[y][x]["kind"] != "Keep"]
    lines = []
    for (x, y) in random.sample(done, min(count, len(done))):
        t = settlement[y][x]
        loss = random.randint(lo, hi)
        t["condition"] = max(0, t["condition"] - loss)
        lines.append(f"{t['kind']} condition -{loss}%")
    recount()
    return lines

def update_construction(dt):
    speed = 1.0 + 0.15 * blevels["Town Hall"]
    changed = False
    for row in settlement:
        for t in row:
            if not t:
                continue
            if t["build_left"] > 0:
                t["build_left"] -= dt * speed
                if t["build_left"] <= 0:
                    t["build_left"] = 0
                    changed = True
                    notify(t["kind"] + " construction complete.")
                    play_sound("build", 0.6)
            elif t["upgrade_left"] > 0:
                t["upgrade_left"] -= dt * speed
                if t["upgrade_left"] <= 0:
                    t["upgrade_left"] = 0
                    t["level"] += 1
                    changed = True
                    notify(f"{t['kind']} upgraded to level {t['level']}.")
                    play_sound("build", 0.6)
    if changed:
        recount()

# -------------------- ECONOMY -------------------------------

def building_production():
    pop_income = collect_taxes()
    lm = labor_mult()
    resources["Food"] += int(round((blevels["Farm"] * 4 + blevels["Granary"] * 3) * lm))
    farm_food = int(round((blevels["Farm"] * 4 + blevels["Granary"] * 3) * lm))
    resources["Food"] += int(round((blevels["Fishing Hut"] * 4 + blevels["Orchard"] * 3 + blevels["Hunting Lodge"] * 2
                                    + blevels["Windmill"] * 2 + farm_food * 0.15 * blevels["Windmill"]) * lm))
    resources["Gold"] += blevels["Orchard"] + blevels["Townhouse"] + 3 * blevels["Weaver"]
    resources["Leather"] += 2 * blevels["Hunting Lodge"] + 3 * blevels["Tannery"]
    resources["Charcoal"] += 4 * blevels["Charcoal Kiln"]
    resources["Wood"] += int(round(4 * blevels["Carpenter"] * lm))
    resources["Stone"] += int(round(4 * blevels["Stonemason"] * lm))
    resources["Gold"] += pop_income
    resources["Wood"] += max(1, int(round(max(1, blevels["Farm"]) * lm)))
    resources["Stone"] += max(1, int(round(max(1, blevels.get("Workshop", 0) // 2) * lm)))
    resources["Leather"] += (blevels["Farm"] + 1) // 2          # herds: hides come with the farms
    resources["Charcoal"] += 1 + blevels["Farm"] // 3            # woodcutters always burn some charcoal
    resources["Tin"] += (blevels["Mine"] + 1) // 2
    resources["Wood"] += int(round(blevels["Lumber Camp"] * 5 * lm))
    resources["Charcoal"] += 2 * blevels["Lumber Camp"]
    resources["Stone"] += int(round(blevels["Mine"] * 3 * lm))
    resources["Iron Ore"] += int(round(blevels["Mine"] * 2 * lm))
    resources["Copper"] += blevels["Mine"]
    resources["Iron Ore"] += blevels.get("Bloomery", 0)
    resources["Copper"] += blevels.get("Bronze Foundry", 0)
    resources["Tin"] += (blevels.get("Bronze Foundry", 0) + 1) // 2
    resources["Charcoal"] += blevels.get("Blast Furnace", 0)
    # Metallurgy chain: raw materials become progressively better stock.
    if blevels.get("Bloomery", 0) and resources["Iron Ore"] >= 2 and resources["Charcoal"] >= 1:
        batches = min(blevels["Bloomery"], resources["Iron Ore"] // 2, resources["Charcoal"])
        resources["Iron Ore"] -= batches * 2
        resources["Charcoal"] -= batches
        resources["Refined Iron"] += batches
    if blevels.get("Finery Forge", 0) and resources["Refined Iron"] >= 2 and resources["Charcoal"] >= 2:
        batches = min(blevels["Finery Forge"], resources["Refined Iron"] // 2, resources["Charcoal"] // 2)
        resources["Refined Iron"] -= batches * 2
        resources["Charcoal"] -= batches * 2
        resources["High-Carbon Steel"] += batches
    if blevels.get("Blast Furnace", 0) and resources["High-Carbon Steel"] >= 2 and resources["Charcoal"] >= 3:
        batches = min(blevels["Blast Furnace"], resources["High-Carbon Steel"] // 2, resources["Charcoal"] // 3)
        resources["High-Carbon Steel"] -= batches * 2
        resources["Charcoal"] -= batches * 3
        resources["Mono-Steel"] += batches

economy_timer = 0.0
year_timer = 0.0
quota_timer = 0.0

def update_economy(dt):
    global economy_timer, population
    economy_timer += dt
    if economy_timer < 5:
        return
    economy_timer -= 5
    if population < population_cap and resources["Food"] >= 3 and unrest < 70:
        population += 1
    # People and the standing army both eat.
    consumption = max(1, population // 15) + army_total() // 10
    if resources["Food"] < consumption:
        resources["Food"] = 0
        if population > 5:
            population -= 1
            notify("Famine! Your people are starving.")
    else:
        resources["Food"] -= consumption
    building_production()
    realm_tick()
    # Upkeep: army wages and stored equipment.
    upkeep = int(army_total() // 20 * max(0.0, 1.0 - 0.15 * blevels["Quartermaster"]))
    if inventory_count() > 0:
        upkeep += used_capacity() // 100
    resources["Gold"] = max(0, resources["Gold"] - upkeep)

# -------------------- ARMORY PRODUCTION ---------------------

def craft_item(name):
    if name not in ITEMS:
        notify("That item cannot be crafted domestically.")
        return
    slot, tier, workshop, cost, seconds, metal = ITEMS[name]
    if tier > tech_tier:
        notify("Research the required material tier first.")
        return
    if not workshop_available(workshop):
        notify("Build the required workshop: " + workshop)
        return
    if used_capacity() >= rack_capacity:
        notify("Armory racks are full. Build another Armory.")
        return
    multiplier = {"Munition": 0.7, "Standard": 1.0, "Masterwork": 3.0}[selected_quality]
    actual_cost = {k: max(1, int(math.ceil(v * max(0.4, 0.75 - 0.05 * blevels["Armorer"])))) for k, v in cost.items()}   # 0.5.7: cheaper forging
    if selected_quality == "Masterwork":
        actual_cost["Gold"] = actual_cost.get("Gold", 0) + 25
        if population < 20:
            notify("Masterwork requires a larger skilled workforce.")
            return
    if not can_pay(actual_cost):
        notify("Missing for " + name + ": " + missing_text(actual_cost))
        return
    pay(actual_cost)
    duration = max(2, seconds * multiplier * 0.7 * max(0.4, 1.0 - 0.1 * blevels["Armorer"]))
    production_queue.append({"name": name, "time": duration,
                             "total": duration, "quality": selected_quality,
                             "condition": 100})
    notify(name + " added to production queue.")

def update_production(dt):
    for job in production_queue[:]:
        job["time"] -= dt
        if job["time"] <= 0:
            if used_capacity() < rack_capacity:
                add_item(job["name"], 1, job["condition"], job["quality"])
                notify("Crafted: " + job["name"])
            else:
                notify("Production finished, but Armory is full.")
                job["time"] = 1
                continue
            production_queue.remove(job)

def repair_item(name):
    if name not in inventory:
        return
    cond = average_condition(name)
    if cond >= 100:
        notify("This equipment is already battle-ready.")
        return
    cost = {"Iron Ore": 1, "Leather": 1}
    if not can_pay(cost):
        notify("Repair requires 1 Iron Ore and 1 Leather.")
        return
    pay(cost)
    inventory[name]["condition_total"] = inventory[name]["count"] * 100
    notify(name + " repaired to 100%.")

def damage_inventory_item(name, amount):
    # Returns a short report line describing the damage.
    if name not in inventory:
        return ""
    e = inventory[name]
    avg = average_condition(name)
    new_cond = max(0, avg - amount)
    e["condition_total"] = new_cond * e["count"]
    if new_cond == 0:
        if name not in smelt_queue:
            smelt_queue.append(name)
        return name + " shattered (sent to salvage)"
    return f"{name} condition {avg}% -> {new_cond}%"

def smelt_item(name):
    if name not in inventory:
        return
    slot, tier, workshop, cost, seconds, metal = ITEMS.get(
        name, ("", 1, "", {}, 0, 0))
    count = inventory[name]["count"]
    if metal <= 0:
        notify("This item has no recoverable metal.")
        return
    remove_item(name, count)
    recovered = max(1, int(metal * count * 0.35))
    resources["Iron Ore"] += recovered
    notify(f"Smelted {count} {name}; recovered {recovered} metal.")

def buy_market_item(name, price, tier):
    if resources["Gold"] < price:
        notify("Not enough gold.")
        return
    if used_capacity() >= rack_capacity:
        notify("Armory is full.")
        return
    resources["Gold"] -= price
    add_item(name, 1, 100, "Imported")
    notify("Purchased " + name)

def import_item(name, price, tier):
    # Caravan import: one tier above domestic research is allowed.
    if tier > tech_tier + 1:
        notify("Caravans can only import one tier above your research.")
        return
    total_price = int(price * 1.5)
    if resources["Gold"] < total_price:
        notify("Not enough gold for import contract.")
        return
    resources["Gold"] -= total_price
    trade_shipments.append({"name": name, "turns": 3, "price": total_price})
    notify("Caravan contracted. Delivery in 3 economy turns.")

def update_trade():
    for shipment in trade_shipments[:]:
        shipment["turns"] -= 1
        if shipment["turns"] <= 0:
            if used_capacity() < rack_capacity:
                add_item(shipment["name"], 1, 100, "Imported")
                trade_shipments.remove(shipment)
                notify("Caravan delivered " + shipment["name"])
            else:
                shipment["turns"] = 1

# -------------------- MANPOWER / RECRUITMENT ----------------

def army_total():
    return sum(army.values())

def available_population():
    return max(0, population - army_total())

def capacity_left():
    return max(0, troop_capacity - army_total())

def recruit_unlocked(unit):
    return buildings.get(RECRUIT[unit]["needs"], 0) > 0

def recruit(unit, amount=1):
    info = RECRUIT[unit]
    gold, food = info["cost"]
    if not recruit_unlocked(unit):
        notify("Build and finish a " + info["needs"] + " first.")
        return
    if capacity_left() <= 0:
        notify("Troop capacity reached. Upgrade or build Barracks.")
        return
    if available_population() <= 0:
        notify("Not enough available population.")
        return
    n = min(amount, available_population(), capacity_left())
    n = min(n, resources["Gold"] // gold, resources["Food"] // food)
    if n <= 0:
        notify("Not enough gold or food.")
        return
    resources["Gold"] -= gold * n
    resources["Food"] -= food * n
    add_soldiers(unit, 1, n)
    notify(f"Recruited {n} {unit}.")

def army_strength():
    base = army["Infantry"] * 5 + army["Archers"] * 4
    base += army["Spearmen"] * 6 + army["Cavalry"] * 9
    rank_bonus = sum(c * r for k in army for r, c in enumerate(ranks[k])) // 4
    gear_bonus = inventory_count() // 4
    return base + rank_bonus + gear_bonus

# -------------------- RANKS / DRILL -------------------------

def sync_army():
    if ROSTER_READY:
        sync_roster()
    for k in army:
        army[k] = sum(ranks[k])

def add_soldiers(kind, rank, n):
    ranks[kind][rank] += n
    sync_army()

def remove_soldiers(kind, rank, n):
    n = max(0, min(n, ranks[kind][rank]))
    ranks[kind][rank] -= n
    sync_army()
    return n

def avg_rank(kind):
    total = sum(ranks[kind])
    return sum(r * c for r, c in enumerate(ranks[kind])) / float(total) if total else 0.0

def rank_text(kind):
    return " ".join(f"R{r}:{c}" for r, c in enumerate(ranks[kind]))     # every rank 0-8, even empty

def next_training_building():
    if training_cap < 2:
        return "Muster Yard"
    if training_cap < 4:
        return "Town Garrison"
    return "Royal Drill Hall"

def drill(unit, amount):
    # Promote the lowest-ranked soldiers one rank at a time, up to the training cap.
    if training_cap <= 0:
        notify("Build a Barracks before drilling troops.")
        return
    done, stuck = 0, False
    for r in range(0, training_cap):
        while ranks[unit][r] > 0 and done < amount:
            g, f = 6 * (r + 1), 2
            if resources["Gold"] < g or resources["Food"] < f:
                stuck = True
                break
            resources["Gold"] -= g
            resources["Food"] -= f
            ranks[unit][r] -= 1
            ranks[unit][r + 1] += 1
            done += 1
        if stuck:
            break
    sync_army()
    if done:
        notify(f"Drilled {done} {unit} one rank higher.")
    elif stuck:
        notify("Not enough gold or food to drill.")
    else:
        notify(f"No {unit} can be drilled further. Build a {next_training_building()}.")

def emergency_muster():
    # Rank 0 militia: no drill time, no gold, but they are poor fighters.
    n = min(5, available_population(), capacity_left(), resources["Food"] // 5)
    if n <= 0:
        notify("Emergency muster needs population, troop capacity and 5 food each.")
        return
    resources["Food"] -= 5 * n
    add_soldiers("Infantry", 0, n)
    notify(f"{n} peasant militia answered the call.")

# -------------------- KIT (ARMORY -> SOLDIERS) --------------

def quality_class(name):
    # 0 = poor, 1 = standard, 2 = masterwork
    e = inventory[name]
    if e["quality"] == "Masterwork":
        return 2
    if e["quality"] in ("Munition", "Captured") or average_condition(name) < 50:
        return 0
    return 1

def build_pools():
    pools = {"armor": [], "helm": [], "shield": [], "melee": [], "ranged": []}
    for name, e in inventory.items():
        g = GEAR.get(name)
        if not g or e["count"] <= 0:
            continue
        slot, tier, ranged = g
        key = slot if slot != "weapon" else ("ranged" if ranged else "melee")
        pools[key].append([tier, e["count"], quality_class(name)])
    for p in pools.values():
        p.sort(key=lambda q: -q[0])
    return pools

def draw_pool(pool, n=1):
    for p in pool:
        if p[1] > 0:
            p[1] -= min(p[1], n)
            return (p[0], p[2])
    return None

def assign_kits(roster):
    # roster must be sorted by rank (highest first): veterans get the best gear.
    pools = build_pools()
    for r in roster:
        if r.get("kit"):
            continue                                       # mercenaries bring their own gear
        n = r.get("weight", 1)
        kind = r["kind"]
        armor = draw_pool(pools["armor"], n) or (1, 1)
        helm = draw_pool(pools["helm"], n) or (0, 1)
        shield = (draw_pool(pools["shield"], n) if kind in ("Infantry", "Spearmen") else None) or (0, 1)
        weapon = draw_pool(pools["ranged" if kind == "Archers" else "melee"], n) or (0, 1)
        r["kit"] = {"armor": armor, "helm": helm, "shield": shield, "weapon": weapon}

_kit_cache = {"key": None, "val": None}

def kit_summary():
    key = (tuple(sorted((n, e["count"], e["quality"]) for n, e in inventory.items())),
           tuple(tuple(v) for v in ranks.values()))
    if _kit_cache["key"] == key:
        return _kit_cache["val"]
    roster = []
    for k in army:
        for r in range(8, -1, -1):
            roster.extend({"kind": k, "rank": r, "weight": 1} for _ in range(ranks[k][r]))
    roster.sort(key=lambda x: -x["rank"])
    assign_kits(roster)
    out = {"n": len(roster), "armor": 0, "helm": 0, "shield": 0, "weapon": 0}
    for r in roster:
        out["armor"] += 1 if r["kit"]["armor"][0] >= 2 else 0
        out["helm"] += 1 if r["kit"]["helm"][0] >= 1 else 0
        out["shield"] += 1 if r["kit"]["shield"][0] >= 1 else 0
        out["weapon"] += 1 if r["kit"]["weapon"][0] >= 1 else 0
    _kit_cache["key"], _kit_cache["val"] = key, out
    return out

# -------------------- COMMANDER MOVEMENT --------------------

def update_commander(dt):
    dx = commander_target[0] - commander_pos[0]
    dy = commander_target[1] - commander_pos[1]
    distance = math.hypot(dx, dy)
    if distance > 0.08:
        step = min(distance, dt * 1.6)
        commander_pos[0] += dx / distance * step
        commander_pos[1] += dy / distance * step

# -------------------- WORLD MAP / CONQUEST -----------------

def adjacent_to_kingdom(x, y):
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_W and 0 <= ny < MAP_H and territories[ny][nx]["owner"] == 1:
            return True
    return False

def enemy_force_size(tile):
    owned = sum(1 for row in territories for t in row if t["owner"] == 1)
    grow = min(4.0, 1.0 + 0.07 * max(0, owned - 1) + 0.04 * max(0, year - 1))   # no longer stops at 67
    return int(clamp(int(tile["strength"] * 0.7 * grow), 5, 220))

def join_ongoing(x, y):
    # A legion or guard force is already fighting for this land: your army marches into that same battle.
    global battle, state, battle_paused
    b = next((q for q in active_battles() if q.get("scn") and tuple(q["target"]) == (x, y)
              and not q["over"] and q["result"] is None and not q.get("spec")), None)
    if b is None:
        pg = next((q for q in pings if tuple(q["tile"]) == (x, y) and q["scn"].get("kind") == "legion"), None)
        if pg is None:
            return False
        view_ping(pg["id"])
        b = battle if (battle is not None and battle["result"] is None and battle.get("scn")) else None
        if b is None:
            return False
    ents = player_roster_entries()
    ids = [sid for e in ents for sid in e["sids"]]
    if len(ids) < 3 or resources["Food"] < 20:
        notify("Need at least 3 free soldiers and 20 food to join the fight.")
        return True
    resources["Food"] -= 20
    eta = 6.0
    b.setdefault("backup", []).append({"legion": 0, "tag": "Y", "name": "YOUR ARMY", "ids": ids, "left": eta, "eta": eta,
                                       "arrived": False, "own": True, "cmd_name": commander["name"]})
    b.setdefault("backup_ids", set()).update(ids)
    b["log"].append((b["t"], "Your army marches to join the battle, ETA %ds" % int(eta)))
    b["join_banner"] = ("YOUR ARMY IS COMING FROM THE REAR", b["t"])
    del b["log"][:-6]
    if b in bg_battles:
        switch_battle(bg_battles.index(b))
    else:
        battle = b
    battle_paused = False
    state = "BATTLE"
    notify("Your army joins the fight for %s." % b["name"], 4.0)
    return True

def start_conquest():
    x, y = selected_tile
    tile = territories[y][x]
    if tile["owner"] != 1 and adjacent_to_kingdom(x, y) and join_ongoing(x, y):
        return
    if main_battle_on(x, y):
        notify("You are already fighting for this land.")
        return
    if tile["owner"] == 1 or not adjacent_to_kingdom(x, y):
        notify("Select an unowned adjacent territory.")
        return
    if mp["on"] and mp_conquest_gate(x, y):
        return
    if reserve_count() < 3 or resources["Food"] < 20:
        notify("Need at least 3 soldiers and 20 food.")
        return
    if active_battles() and free_reserve() < 5:
        notify(f"Only {free_reserve()} free soldiers: your army is fighting elsewhere.")
        return
    resources["Food"] -= 20
    start_battle(x, y)

# -------------------- AUDIO (SYNTHESIZED) -------------------
# Every sound is generated in code, so no sound files are needed.

audio = {"ready": False, "ok": False, "rate": 22050, "ch": 1, "sounds": {}}
mute_sim = False
duck_timer = 0.0

def _noise():
    return random.uniform(-1.0, 1.0)

def _sine(f, t):
    return math.sin(6.283185307 * f * t)

def _saw(f, t):
    return 2.0 * ((f * t) % 1.0) - 1.0

def _sq(f, t):
    return 1.0 if (f * t) % 1.0 < 0.5 else -1.0

def _make_sound(fn, dur, vol=0.6):
    rate = audio["rate"]
    buf = array.array("h")
    for i in range(int(rate * dur)):
        v = fn(i / float(rate)) * vol
        s = int(max(-1.0, min(1.0, v)) * 32000)
        buf.append(s)
        if audio["ch"] == 2:
            buf.append(s)
    return pygame.mixer.Sound(buffer=buf.tobytes())

def _impact(surface, weapon):
    wp = {"blade": 1.0, "spear": 0.8, "arrow": 1.3}[weapon]
    wl = 0.6 if weapon == "arrow" else 1.0
    if surface == "flesh":      # heavy wet slash / thump
        return (lambda t: (_sine(95 * wp, t) * 0.9 + _noise() * 0.25 * math.exp(-t * 40))
                * math.exp(-t * 22)), 0.16 * wl
    if surface == "wood":       # sharp wooden crack
        return (lambda t: (_noise() * 0.8 * math.exp(-t * 60)
                           + _sine(320 * wp, t) * 0.6 * math.exp(-t * 35))), 0.14 * wl
    if surface == "mail":       # metallic scrape / rattle
        return (lambda t: (_noise() * 0.5 * math.exp(-t * 18)
                           + _sine(1250 * wp + 40 * _sine(30, t), t) * 0.5 * math.exp(-t * 20))), 0.22 * wl
    # plate: high ringing clang
    return (lambda t: (_sine(1800 * wp, t) + 0.7 * _sine(2750 * wp, t)
                       + 0.5 * _sine(3520 * wp, t)) * 0.35 * math.exp(-t * 9)), 0.4 * wl

def _horn(f0, f1, dur):
    def fn(t):
        f = f0 + (f1 - f0) * min(1.0, t / max(0.01, dur - 0.2))
        env = min(1.0, t / 0.05) * min(1.0, max(0.0, (dur - t) / 0.2))
        vib = 1.0 + 0.01 * _sine(6, t)
        return (_saw(f * vib, t) * 0.5 + _sq(f * 0.5, t) * 0.25) * env
    return fn, dur

def _drums(times, freq):
    def fn(t):
        v = 0.0
        for t0 in times:
            if t >= t0:
                x = t - t0
                v += (_sine(freq, x) + _noise() * 0.3 * math.exp(-x * 40)) * math.exp(-x * 9)
        return v
    return fn, max(times) + 0.5

def _bugle(notes):
    def fn(t):
        for (a, b, f) in notes:
            if a <= t < b:
                env = min(1.0, (t - a) / 0.02) * min(1.0, (b - t) / 0.04)
                return _sq(f, t) * 0.45 * env
        return 0.0
    return fn, max(n[1] for n in notes) + 0.05

def build_sounds():
    snd = audio["sounds"]
    for surface in ("flesh", "wood", "mail", "plate"):
        for weapon in ("blade", "spear", "arrow"):
            fn, dur = _impact(surface, weapon)
            snd[weapon + "_" + surface] = _make_sound(fn, dur, 0.7)
    # Command motifs: Charge = rising horn, Hold = triple low drum,
    # Flank = rapid twin bugle, Retreat = falling horn.
    fn, dur = _horn(196, 392, 1.1)
    snd["m_CHARGE"] = _make_sound(fn, dur, 0.5)
    fn, dur = _drums([0.0, 0.3, 0.6], 70)
    snd["m_HOLD"] = snd["m_SHIELD WALL"] = _make_sound(fn, dur, 0.8)
    fn, dur = _bugle([(0.0, 0.15, 523), (0.2, 0.35, 523), (0.4, 0.8, 659)])
    snd["m_FLANK"] = _make_sound(fn, dur, 0.5)
    fn, dur = _horn(392, 196, 1.2)
    snd["m_RETREAT"] = _make_sound(fn, dur, 0.5)
    fn, dur = _bugle([(0.0, 0.2, 330), (0.25, 0.5, 392)])
    snd["m_ADVANCE"] = _make_sound(fn, dur, 0.4)
    # Massed volley boom, cloth flap, and the commander-fall heartbeat and ringing.
    snd["volley"] = _make_sound(lambda t: (_noise() * 0.6 + _sine(55, t)) * math.exp(-t * 6), 0.45, 0.8)
    snd["flap"] = _make_sound(lambda t: _noise() * math.exp(-t * 28) * (0.6 + 0.4 * _sine(18, t)), 0.18, 0.5)
    fn, dur = _drums([0.0, 0.35], 55)
    snd["heartbeat"] = _make_sound(fn, dur, 0.9)
    snd["ring"] = _make_sound(lambda t: _sine(3100, t) * 0.25 * math.exp(-t * 2.0), 1.6, 0.5)

def build_sounds2():
    snd = audio["sounds"]
    e = math.exp
    snd["parry"] = _make_sound(lambda t: (_sine(2400, t) * 0.5 + _sine(3600, t) * 0.3 + _noise() * 0.25 * e(-t * 80)) * e(-t * 16), 0.3, 0.6)
    snd["block"] = _make_sound(lambda t: _sine(150, t) * 0.8 * e(-t * 28) + _noise() * 0.5 * e(-t * 70), 0.2, 0.8)
    snd["crit"] = _make_sound(lambda t: (_sine(70, t) + _noise() * 0.5 * e(-t * 30)) * e(-t * 14) + _sine(1800, t) * 0.2 * e(-t * 25), 0.3, 0.8)
    snd["whoosh"] = _make_sound(lambda t: _noise() * math.sin(3.14159 * t / 0.18) * 0.3, 0.18, 0.5)
    snd["thunder"] = _make_sound(lambda t: (_noise() * 0.7 + _sine(48, t) * 0.6) * e(-t * 1.6) * min(1.0, t * 12), 2.0, 0.7)
    snd["rain"] = _make_sound(lambda t: _noise() * (0.5 + 0.5 * _sine(2.5, t)) * 0.3 * min(1.0, t * 6) * min(1.0, (2.2 - t) * 6), 2.2, 0.5)
    fn, dur = _bugle([(0.0, 0.18, 392), (0.22, 0.4, 523), (0.45, 1.0, 659)])
    snd["horn_backup"] = _make_sound(fn, dur, 0.6)
    snd["build"] = _make_sound(lambda t: (_sine(660, t) * e(-t * 6) + (_sine(990, t) * e(-(t - 0.12) * 6) if t > 0.12 else 0.0)) * 0.5, 0.7, 0.6)
    snd["coin"] = _make_sound(lambda t: _sine(1568, t) * e(-t * 14) + (_sine(2093, t) * e(-(t - 0.07) * 12) if t > 0.07 else 0.0), 0.4, 0.4)
    fn, dur = _bugle([(0.0, 0.12, 392), (0.14, 0.3, 523)])
    snd["recruit"] = _make_sound(fn, dur, 0.5)
    snd["click"] = _make_sound(lambda t: _noise() * e(-t * 160) * 0.6 + _sine(900, t) * e(-t * 90) * 0.3, 0.05, 0.5)
    fn, dur = _drums([0.0, 0.13, 0.26, 0.39], 110)
    snd["gallop"] = _make_sound(fn, dur, 0.5)
    fn, dur = _bugle([(0.0, 0.2, 523), (0.25, 0.45, 659), (0.5, 1.1, 784)])
    snd["victory"] = _make_sound(fn, dur, 0.6)
    fn, dur = _horn(262, 131, 1.3)
    snd["defeat"] = _make_sound(fn, dur, 0.5)

def init_audio():
    if audio["ready"]:
        return
    audio["ready"] = True
    try:
        pygame.mixer.quit()
        pygame.mixer.init(22050, -16, 1, 512)
        info = pygame.mixer.get_init()
        if not info or info[1] != -16:
            return
        audio["rate"], audio["ch"] = info[0], info[2]
        pygame.mixer.set_num_channels(16)
        build_sounds()
        try:
            build_sounds2()
        except Exception:
            pass
        audio["ok"] = True
    except Exception:
        audio["ok"] = False
        audio["sounds"] = {}

def play_sound(name, vol=1.0):
    if not (settings["sound"] and audio["ok"]) or mute_sim:
        return
    s = audio["sounds"].get(name)
    if s is not None:
        try:
            s.set_volume(clamp(vol * settings.get("sfx_vol", 100) / 100.0, 0.0, 1.0))
            s.play()
        except Exception:
            pass

def zoom_loudness():
    # Individual fighting is loud when zoomed in and fades out as the view zooms out.
    return clamp((cam["zoom"] - 0.45) / 0.7, 0.0, 1.0)

def flush_sfx(b):
    q = b["sfx"]
    if not q:
        return
    vol = zoom_loudness() * (0.25 if duck_timer > 0 else 1.0) * 0.8
    if vol > 0.03:
        for name in random.sample(q, min(4, len(q))):
            play_sound(name, vol)
    del q[:]

# -------------------- SAVE / LOAD / SETTINGS ----------------

def _base_dir():
    env = os.environ.get("KAW_SAVE_DIR")
    if env:
        return env
    try:
        d = os.path.dirname(os.path.abspath(__file__))
        # Launched through the auto-updater: keep saves OUT of its disposable .cache folder.
        if os.path.basename(d) == ".cache":
            d = os.path.dirname(d)
        return d
    except NameError:
        return os.getcwd()

SAVE_DIR = _base_dir()
SAVE_SLOTS = ["s1", "s2", "s3"]
AUTO_SLOTS = ["a1", "a2", "a3"]
SAVE_FILES = {k: os.path.join(SAVE_DIR, f"kaw_{k}.json") for k in SAVE_SLOTS + AUTO_SLOTS}
LEGACY_FILES = {"s1": os.path.join(SAVE_DIR, "kaw_save.json"),
                "a1": os.path.join(SAVE_DIR, "kaw_autosave.json")}
SETTINGS_FILE = os.path.join(SAVE_DIR, "kaw_settings.json")
autosave_timer = 0.0
version_taps = [0, 0]          # [tap count, time of last tap]

def battle_in_progress():
    return bool(active_battles())

def snapshot():
    return {
        "version": 2, "time": time.time(), "modded": mods["modded"],
        "year": year, "year_timer": year_timer, "economy_timer": economy_timer,
        "population": population, "resources": resources,
        "settlement": settlement, "army": army, "ranks": ranks,
        "commander": commander, "tech_tier": tech_tier, "doctrine": sorted(doctrine),
        "inventory": inventory, "quality": selected_quality,
        "production_queue": production_queue, "smelt_queue": smelt_queue,
        "repair_queue": repair_queue,
        "trade_shipments": trade_shipments, "quota_targets": quota_targets,
        "territories": territories, "selected_tile": list(selected_tile),
        "commander_pos": commander_pos,
        "tax_rate": tax_rate, "unrest": unrest, "escort_level": escort_level,
        "convoys": convoys, "contracts": contracts, "price_event": price_event,
        "export_flags": sorted(export_flags),
        "away": away, "roster": roster, "next_sid": next_sid,
        "legions": legions, "hired": hired, "candidates": candidates,
        "next_cmd": next_cmd, "next_legion": next_legion, "playtime": playtime, "mercs": mercs,
        "next_cv": next_cv, "tutorial": tutorial_done, "escort_size": escort_size, "version": 3,
        "attack_share": attack_share, "team_colors": team_colors, "recruit_targets": recruit_targets, "duty_targets": duty_targets
    }

def apply_snapshot(d):
    global year, year_timer, economy_timer, population, tech_tier
    global selected_quality, selected_tile, battle, sel_tile, selected_item
    global tax_rate, unrest, escort_level, price_event, price_timer, next_sid
    global ROSTER_READY, next_cmd, next_legion, playtime, next_cv, sel_legion, escort_size, attack_share
    year = int(d["year"])
    year_timer = float(d.get("year_timer", 0.0))
    economy_timer = float(d.get("economy_timer", 0.0))
    population = int(d["population"])
    tech_tier = int(d.get("tech_tier", 0))
    doctrine.clear()
    doctrine.update(k for k in d.get("doctrine", []) if k in DOC_INDEX)
    selected_quality = d.get("quality", "Munition")
    for target, key in ((resources, "resources"), (army, "army"),
                        (inventory, "inventory"), (quota_targets, "quota_targets")):
        target.clear()
        target.update(d[key])
    ranks.clear()
    ranks.update({k: list(v) for k, v in d["ranks"].items()})
    commander.clear()
    commander.update({"name": "Lord Aldric", "level": 1, "xp": 0})
    commander.update(d["commander"])
    merc_reset()
    if isinstance(d.get("mercs"), dict):
        mercs.update(d["mercs"])
    if commander.get("style") not in STYLES:
        commander["style"] = random.choice(STYLE_LIST)
    for y in range(SET_H):
        for x in range(SET_W):
            settlement[y][x] = d["settlement"][y][x]
    production_queue[:] = d.get("production_queue", [])
    smelt_queue[:] = d.get("smelt_queue", [])
    trade_shipments[:] = d.get("trade_shipments", [])
    terr = d["territories"]
    if len(terr) != MAP_H or len(terr[0]) != MAP_W:
        terr = make_territories()          # very old, smaller world
        notify("Old save: the world map had to be rebuilt.", 5.0)
    for row in terr:
        for tl in row:
            init_tile(tl)
    names = [tl.get("name") for row in terr for tl in row]
    if len(set(names)) < len(names):
        unique_names(terr)                  # old saves had several lands with the same name
    territories[:] = terr
    selected_tile = tuple(d.get("selected_tile", CAPITAL))
    tax_rate = int(d.get("tax_rate", 2))
    unrest = float(d.get("unrest", 12.0))
    escort_level = int(d.get("escort_level", 1))
    convoys[:] = d.get("convoys", []) if terr is d["territories"] else []
    contracts[:] = d.get("contracts", [])
    away[:] = d.get("away", []) if terr is d["territories"] or True else []
    price_event = d.get("price_event")
    price_timer = 60.0
    export_flags.clear()
    export_flags.update(d.get("export_flags", []))
    del event_log[:]
    commander_pos[:] = d.get("commander_pos", [5.0, 4.0])
    commander_target[:] = commander_pos
    ROSTER_READY = False
    roster[:] = d.get("roster", [])
    for s in roster:
        s.setdefault("inj", 0.0)
        s.setdefault("duty", "reserve")
        s.setdefault("sk", 0)
        s.setdefault("di", 0)
        s.setdefault("skxp", 0.0)
        s.setdefault("dixp", 0.0)
    legions[:] = d.get("legions", [])
    hired[:] = d.get("hired", [])
    candidates[:] = d.get("candidates", [])
    if not candidates:
        refresh_candidates()
    next_cmd = int(d.get("next_cmd", 1 + max([c["id"] for c in hired + candidates] or [0])))
    next_legion = int(d.get("next_legion", 1 + max([g["id"] for g in legions] or [0])))
    next_cv = int(d.get("next_cv", 1000))
    playtime = float(d.get("playtime", 0.0))
    sel_legion = legions[0]["id"] if legions else None
    pings[:] = []
    tutorial_done.clear()
    tutorial_done.update(d.get("tutorial", {}))
    attack_share = int(d.get("attack_share", 100))
    team_colors.update({"sec": 0, "grd": 0, "leg": 0})
    team_colors.update({k: int(v) for k, v in d.get("team_colors", {}).items() if k in team_colors})
    recruit_targets.update({k: 0 for k in recruit_targets})
    recruit_targets.update({k: int(v) for k, v in d.get("recruit_targets", {}).items() if k in recruit_targets})
    duty_targets.clear()
    duty_targets.update({k: int(v) for k, v in d.get("duty_targets", {}).items()})
    escort_size = int(d.get("escort_size", 5))
    if escort_size not in ESCORT_SIZES:
        escort_size = 5
    for cv in convoys:
        cv["hold"] = False
        cv.setdefault("id", new_cv_id())
    for L in legions:
        L.setdefault("stance", "BALANCED")
        L.setdefault("ready", False)
        L.setdefault("done", 0)
    for s in roster:
        fix_look(s.get("look"), s.get("name", ""))
    for c in hired + candidates:
        fix_look(c.get("look"), c.get("name", ""))
    next_sid = int(d.get("next_sid", 1 + max([s["id"] for s in roster] or [0])))
    battle = None
    sel_tile = None
    selected_item = None
    repair_queue[:] = d.get("repair_queue", [])
    recount()
    ROSTER_READY = True
    sync_army()
    audit_duties()                       # old territory squads and orphaned posts return to reserve

INITIAL_JSON = None   # taken in the main section once every table exists

def new_game():
    global state, game_started
    global autosave_timer, playtime
    d = json.loads(INITIAL_JSON)
    autosave_timer = 0.0
    playtime = 0.0
    d["territories"] = make_territories()
    d["roster"] = []
    d["next_sid"] = 1
    d["legions"], d["hired"], d["candidates"], d["playtime"] = [], [], [], 0.0
    apply_snapshot(d)
    refresh_candidates()
    commander["style"] = random.choice(STYLE_LIST)
    mods["modded"] = False
    mods["free"] = mods["god"] = mods["win"] = False
    game_started = True
    state = "KINGDOM"
    notify("A new reign begins.")

def _bak(path):
    return path + ".bak"

def _read_json(path):
    try:
        with open(path) as fh:
            d = json.load(fh)
        if isinstance(d, dict) and "year" in d and "settlement" in d:
            return d
    except Exception:
        pass
    return None

def read_save(slot):
    # Newest readable copy: the file itself, else its backup.
    p = SAVE_FILES[slot]
    d = _read_json(p) or _read_json(_bak(p))
    if d is None and slot in LEGACY_FILES:
        d = _read_json(LEGACY_FILES[slot])
    return d

def migrate_legacy():
    # Old single-file saves become slot 1 / autosave 1 (never overwriting anything).
    for slot, old in LEGACY_FILES.items():
        try:
            if os.path.exists(old) and not os.path.exists(SAVE_FILES[slot]) \
                    and _read_json(old):
                with open(old) as src, open(SAVE_FILES[slot], "w") as dst:
                    dst.write(src.read())
        except Exception:
            pass

def autosave_ok():
    return bool(settings["autosave"] and not mods["active"] and game_started and not mp["on"]
                and not battle_in_progress() and playtime >= 20.0)

def pick_auto_slot():
    best, best_t = None, 1e18
    for slot in AUTO_SLOTS:
        d = read_save(slot)
        t = d.get("time", 0) if d else -1
        if t < best_t:
            best, best_t = slot, t
    return best

def write_slot(slot, data):
    p = SAVE_FILES[slot]
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
    except Exception:
        pass
    tmp = p + ".tmp"
    with open(tmp, "w") as fh:
        fh.write(data)
        fh.flush()
        try:
            os.fsync(fh.fileno())
        except Exception:
            pass
    with open(tmp) as fh:                      # read it back before trusting it
        back = json.load(fh)
    if back.get("year") is None:
        raise ValueError("verify failed")
    if _read_json(p):                          # keep the last good file as a backup
        os.replace(p, _bak(p))
    os.replace(tmp, p)

def save_game(slot, quiet=False):
    if mp["on"]:
        if not quiet:
            notify("Versus matches cannot be saved.")
        return False
    if battle_in_progress():
        if not quiet:
            notify("Finish the battle before saving.")
        return False
    if slot == "auto":
        slot = pick_auto_slot()
    elif slot == "manual":
        slot = "s1"
    try:
        write_slot(slot, json.dumps(snapshot()))
    except Exception as exc:
        notify("Save failed: " + str(exc)[:60])
        return False
    if not quiet:
        notify(f"Saved to slot {slot[1]}." if slot in SAVE_SLOTS else "Autosaved.")
    else:
        notify("Autosaved.", 1.5)
    return True

def save_summary(slot):
    if slot == "auto":
        slot = newest_auto()
        if not slot:
            return "empty"
    d = read_save(slot)
    if not d:
        return "empty"
    stamp = time.strftime("%d %b %H:%M", time.localtime(d.get("time", 0)))
    pt = int(d.get("playtime", 0) // 60)
    return f"Year {d.get('year', '?')}, {d.get('population', '?')} people, {pt}m, {stamp}" \
           + (" [modded]" if d.get("modded") else "")

def newest_auto():
    best, best_t = None, -1
    for slot in AUTO_SLOTS:
        d = read_save(slot)
        if d and d.get("time", 0) > best_t:
            best, best_t = slot, d.get("time", 0)
    return best

def newest_slot():
    best, best_t = None, -1
    for slot in SAVE_FILES:
        d = read_save(slot)
        if d and d.get("time", 0) > best_t:
            best, best_t = slot, d.get("time", 0)
    return best

def load_game(slot):
    global state, game_started
    if slot == "auto":
        slot = newest_auto() or "a1"
    elif slot == "manual":
        slot = "s1"
    d = read_save(slot)
    if not d:
        notify("No save in that slot.")
        return False
    backup = None
    if game_started:
        try:
            backup = json.dumps(snapshot())
        except Exception:
            backup = None
    try:
        apply_snapshot(d)
    except Exception:
        if backup:                              # never leave a half-loaded world
            try:
                apply_snapshot(json.loads(backup))
            except Exception:
                pass
        notify("That save is damaged and could not be loaded.")
        return False
    global playtime
    playtime = max(playtime, 20.0)              # a loaded game may autosave straight away
    if d.get("modded"):
        mods["modded"] = True
    game_started = True
    state = "KINGDOM"
    notify("Game loaded.")
    return True

def save_settings():
    try:
        with open(SETTINGS_FILE, "w") as fh:
            json.dump(settings, fh)
    except Exception:
        pass

def load_settings():
    try:
        with open(SETTINGS_FILE) as fh:
            d = json.load(fh)
        for k in settings:
            if k in d and type(d[k]) == type(settings[k]):
                settings[k] = d[k]
    except Exception:
        pass
    if settings["fps"] not in (30, 45, 60):
        settings["fps"] = 60

load_settings()
migrate_legacy()

def autosave_tick(dt):
    global autosave_timer
    autosave_timer += dt
    if autosave_timer >= settings["autosave_interval"]:
        autosave_timer = 0.0
        if autosave_ok():
            save_game("auto", True)

# -------------------- MOD MENU (SECRET) ---------------------

def tap_version():
    # Seven quick taps on the version label unlock the mod menu.
    now = pygame.time.get_ticks()
    if now - version_taps[1] > 2500:
        version_taps[0] = 0
    version_taps[0] += 1
    version_taps[1] = now
    if version_taps[0] >= 7 and not mods["unlocked"]:
        mods["unlocked"] = True
        notify("Mod menu unlocked.", 3.0)

def activate_mods():
    # Opening the mod menu marks the game modded and switches autosave off.
    mods["active"] = True
    mods["modded"] = True
    if settings["autosave"]:
        settings["autosave"] = False
        save_settings()
        notify("Mod menu active: autosave turned off.", 4.0)

def deactivate_mods():
    mods["active"] = False
    mods["unlocked"] = False
    mods["free"] = mods["god"] = mods["win"] = False
    version_taps[0] = 0
    notify("Mod menu closed. Saves stay flagged as modded.", 4.0)

def mod_action(key):
    global tech_tier
    if key == "MOD_RES":
        for k in resources:
            resources[k] += 1000
        notify("+1000 of every resource.")
    elif key == "MOD_TECH":
        tech_tier = len(tech_names) - 1
        doctrine.update(DOC_INDEX.keys())
        notify("All research unlocked.")
    elif key == "MOD_BUILD":
        for row in settlement:
            for t in row:
                if t and t["build_left"] > 0:
                    t["build_left"] = 0.0
                if t and t["upgrade_left"] > 0:
                    t["upgrade_left"] = 0.0
                    t["level"] += 1
        recount()
        notify("All construction finished.")
    elif key == "MOD_TROOPS":
        for k in army:
            ranks[k][1] += 10
        sync_army()
        notify("+10 soldiers of every type.")
    elif key == "MOD_PROMOTE":
        for k in army:
            for r in range(7, -1, -1):
                ranks[k][r + 1] += ranks[k][r]
                ranks[k][r] = 0
        sync_army()
        notify("Every soldier promoted one rank.")
    elif key == "MOD_CMD":
        commander["level"] = min(10, commander["level"] + 1)
        commander["xp"] = 0
        notify(f"Commander is now level {commander['level']}.")
    elif key == "MOD_CAPTURE":
        x, y = selected_tile
        territories[y][x]["owner"] = 1
        territories[y][x]["faction"] = "Realm"
        territories[y][x]["raid"] = 0.0
        notify("Selected territory captured.")
    elif key in ("MOD_FREE", "MOD_GOD", "MOD_WIN"):
        name = {"MOD_FREE": "free", "MOD_GOD": "god", "MOD_WIN": "win"}[key]
        mods[name] = not mods[name]
        notify(name.upper() + (" on." if mods[name] else " off."))

# -------------------- UPDATE 5: TREASURY, LOGISTICS, CONTRACTS ----

def log_event(text, announce=False):
    event_log.append(text)
    del event_log[:-6]
    if announce:
        notify(text, 3.5)

# ---- taxes and unrest

def class_counts():
    pop = civilians()
    nobles = 1 + 3 * blevels["Manor"]
    merchants = 2 * blevels["Market"] + pop // 25
    artisans = (2 * (blevels["Workshop"] + blevels["Blacksmith"] + blevels["Armory"])
                + pop // 10)
    peasants = max(0, pop - nobles - merchants - artisans)
    return {"Peasants": peasants, "Artisans": artisans,
            "Merchants": merchants, "Nobility": nobles}

CLASS_YIELD = {"Peasants": 0.25, "Artisans": 0.7, "Merchants": 1.6, "Nobility": 3.5}

def unrest_mult():
    return max(0.4, 1.0 - max(0.0, unrest - 50.0) / 100.0)

def tax_income():
    cc = class_counts()
    base = sum(cc[k] * CLASS_YIELD[k] for k in cc)
    base += 2 * blevels["Town Hall"]
    return base * TAX_LEVELS[tax_rate][1] * unrest_mult()

def unrest_target():
    t = TAX_LEVELS[tax_rate][2]
    t -= min(20, 3 * (blevels["Barracks"] + blevels["Watchtower"] + blevels["Town Hall"]))
    t -= 4 * blevels["Tavern"] + min(12, 0.2 * sum(1 for s in roster if s["duty"].startswith("grd")))
    if resources["Food"] < max(3, population // 5):
        t += 15
    return clamp(t, 0, 100)

def collect_taxes():
    return int(round(tax_income()))

def update_unrest():
    global unrest, population
    target = unrest_target()
    if unrest < target:
        unrest = min(target, unrest + 2.0)
    else:
        unrest = max(target, unrest - 2.5)
    if unrest > 80 and random.random() < 0.15:
        loss = int(resources["Gold"] * 0.1)
        resources["Gold"] -= loss
        if population > 6:
            population -= 1
        cands = [t for row in settlement for t in row if t and t["build_left"] <= 0]
        if cands:
            random.choice(cands)["condition"] = max(5, random.choice(cands)["condition"] - 10)
        recount()
        log_event(f"Riots! {loss} gold looted and buildings damaged.", True)

# ---- territory rent

def market_bonus():
    return 1.0 + 0.1 * blevels["Market"] + 0.1 * blevels["Trade Post"]

def realm_tick():
    # Once per economy turn: unrest and rent stockpiles in every owned territory.
    update_unrest()
    heal_roster()
    mb = market_bonus()
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] != 1 or (x, y) == CAPITAL or t["raid"] > 0:
                continue
            st = t["stock"]
            cap = settle_stock_cap(x, y)
            mb2 = mb * settle_rent_mult(x, y)
            sd = settle_at(x, y)
            if sd and sd["type"] == "Supply Depot":
                mb2 *= 1.0 + 0.15 * sd["level"]
            st["Gold"] = min(cap, st["Gold"] + t["gold"] * 0.10 * mb2)
            st["Food"] = min(cap, st["Food"] + t["food"] * 0.08 * mb2)
            st[t["res"]] = min(cap, st[t["res"]] + 1.3 * mb2)

def rent_per_minute():
    n, total = 0, 0.0
    for row in territories:
        for t in row:
            if t["owner"] == 1 and t["raid"] <= 0 and t is not territories[CAPITAL[1]][CAPITAL[0]]:
                n += 1
                total += t["gold"] * 0.10 * market_bonus() * 12
    return n, total

# ---- supply routes

STEP_T = 6.0
GUARD_COST = [0, 8, 20, 40]
FACTION_RISK = {"Bandits": 0.16, "Tribes": 0.11, "Kingdom": 0.09, "Free Folk": 0.02}

def owned_path(sx, sy):
    prev = {(sx, sy): None}
    queue = [(sx, sy)]
    qi = 0
    found = False
    while qi < len(queue):
        cur = queue[qi]
        qi += 1
        if cur == CAPITAL:
            found = True
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cur[0] + dx, cur[1] + dy
            if 0 <= nx < MAP_W and 0 <= ny < MAP_H and (nx, ny) not in prev:
                t = territories[ny][nx]
                if t["owner"] == 1 and t["raid"] <= 0:
                    prev[(nx, ny)] = cur
                    queue.append((nx, ny))
    if not found:
        return None
    path, cur = [], CAPITAL
    while cur is not None:
        path.append(list(cur))
        cur = prev[cur]
    path.reverse()
    return path

def hostile_neighbours(x, y):
    out = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_W and 0 <= ny < MAP_H and territories[ny][nx]["owner"] != 1 \
                and not (mp["on"] and territories[ny][nx]["owner"] == 2):
            out.append(territories[ny][nx])
    return out

def defence_mult():
    return max(0.35, 1.0 - 0.05 * (blevels["Watchtower"] + blevels["Gatehouse"]
                                    + blevels["Walls"]))

def route_risk(x, y, guard=0):
    risk = 0.0
    for n in hostile_neighbours(x, y):
        risk += FACTION_RISK.get(n["faction"], 0.05) * (0.6 + n["strength"] / 60.0)
    return min(0.6, risk * (1.0 - 0.22 * guard) * defence_mult() * settle_route_factor(x, y)
               * legion_cover())

def ambush(cv, x, y):
    foes = hostile_neighbours(x, y)
    if not foes:
        return
    foe = max(foes, key=lambda n: FACTION_RISK.get(n["faction"], 0) * n["strength"])
    busy = busy_ids()
    sec = [i for i in escort_ids(cv) if i not in busy]       # this convoy's own squad
    count = max(4, int(5 + foe["strength"] * 0.3))
    estr = int(foe["strength"] * 0.8)
    helpers = []
    T = 2
    # Auto legions answer every ambush, wherever it happens.
    sec, T, helpers = legion_help(sec, estr, x, y)
    if len(sec) >= 3:
        cv["hold"] = True
        queue_scenario({"kind": "ambush", "ids": sec, "T": T, "cmd_name": "Escort Sergeant",
                        "tile": [x, y], "cv_id": cv["id"], "name": territories[y][x]["name"],
                        "count": count,
                        "enemy": {"strength": estr, "faction": foe["faction"]},
                        "text": f"{foe['faction']} ambush {cv_label(cv)} at {territories[y][x]['name']}"
                                + (f" ({helpers[0]['name']} rides to help)" if helpers else "")})
        return
    amb = 5 + foe["strength"] * 0.35
    guard = 3 + cv["guard"] * 9 + 3 * min(3, blevels["Watchtower"]) + 1.5 * len(sec)
    where = territories[y][x]["name"]
    if random.random() < guard / (guard + amb):
        for k in cv["cargo"]:
            cv["cargo"][k] = int(cv["cargo"][k] * 0.92)
        log_event(f"Escort beat off {foe['faction']} at {where}.")
        return
    for k in cv["cargo"]:
        cv["cargo"][k] = int(cv["cargo"][k] * 0.45)
    log_event(f"{foe['faction']} ambushed a convoy at {where}!", True)
    t = territories[y][x]
    if (x, y) != CAPITAL and t["raid"] <= 0 and raided_count() < 3 and random.random() < 0.35:
        try_raid(t, foe["faction"], foe["strength"])

def raided_count():
    return sum(1 for row in territories for t in row if t["owner"] == 1 and t["raid"] > 0)

def set_raid(t, faction, strength):
    t["raid"] = 150.0
    t["raid_faction"] = faction if faction != "Realm" else "Bandits"
    t["raid_strength"] = int(clamp(strength * 0.8, 8, 40))
    log_event(f"{t['raid_faction']} raiders blockade {t['name']}!", True)

def dispatch_convoys(dt):
    global convoys
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] != 1 or (x, y) == CAPITAL or t["raid"] > 0:
                continue
            t["cv_timer"] += dt
            if t["cv_timer"] < 40.0:
                continue
            t["cv_timer"] = 0.0
            st = t["stock"]
            if sum(st.values()) < 8:
                continue
            path = owned_path(x, y)
            if path is None:
                continue
            guard = escort_level
            cost = GUARD_COST[guard]
            if cost and resources["Gold"] >= cost:
                resources["Gold"] -= cost
            else:
                guard = 0
            cargo = {k: int(v) for k, v in st.items() if int(v) > 0}
            for k in cargo:
                st[k] -= cargo[k]
            cv = {"path": path, "i": 0, "t": 0.0, "wait": 0.0, "id": new_cv_id(), "hold": False,
                  "cargo": cargo, "guard": guard, "src": [x, y]}
            convoys.append(cv)
            if escort_size:
                take_escort(cv, escort_size)

def deliver(cv):
    parts = []
    for k, v in cv["cargo"].items():
        if v > 0:
            resources[k] += v
            parts.append(f"{v} {k}")
    sx, sy = cv["src"]
    # Tolls: Trade Posts and Supply Depots along the road charge a fee on every delivery.
    toll = 4 * blevels["Trade Post"]
    for (px, py) in cv["path"]:
        s = territories[py][px].get("settle")
        if s and s["type"] in ("Supply Depot", "Fort"):
            toll += 2 * int(s.get("level", 1))
    if toll and parts:
        resources["Gold"] += toll
        parts.append(f"{toll} Gold toll")
    log_event(f"Convoy from {territories[sy][sx]['name']}: " + (", ".join(parts) or "empty"))

def update_logistics(dt):
    global raid_timer
    dispatch_convoys(dt)
    for cv in convoys[:]:
        if cv.get("hold"):
            continue
        cv["t"] += dt
        if cv["t"] < STEP_T:
            continue
        nx, ny = cv["path"][cv["i"] + 1]
        if territories[ny][nx]["raid"] > 0:
            cv["wait"] += dt
            if cv["wait"] > 45:
                sx, sy = cv["src"]
                for k, v in cv["cargo"].items():
                    territories[sy][sx]["stock"][k] = territories[sy][sx]["stock"].get(k, 0) + v
                end_convoy(cv)
                log_event("A convoy turned back at the blockade.")
            continue
        cv["wait"] = 0.0
        cv["t"] = 0.0
        cv["i"] += 1
        if cv["i"] >= len(cv["path"]) - 1:
            deliver(cv)
            end_convoy(cv)
            continue
        if random.random() < route_risk(nx, ny, cv["guard"]):
            ambush(cv, nx, ny)
            if sum(cv["cargo"].values()) <= 0 and not cv.get("hold"):
                end_convoy(cv)
    for row in territories:
        for t in row:
            if t["raid"] > 0:
                t["raid"] -= dt
                if t["raid"] <= 0 and t["owner"] == 1:
                    if t.get("invade"):
                        resolve_invasion(t)
                    else:
                        log_event(f"The raiders leave {t['name']}.")
    raid_timer += dt
    if raid_timer >= 25.0:
        raid_timer = 0.0
        for y in range(MAP_H):
            for x in range(MAP_W):
                t = territories[y][x]
                if t["owner"] != 1 or (x, y) == CAPITAL or t["raid"] > 0:
                    continue
                if raided_count() >= 3:
                    return
                foes = hostile_neighbours(x, y)
                if foes and random.random() < min(0.25, route_risk(x, y, 0) * 0.5) * patrol_factor(x, y):
                    foe = max(foes, key=lambda n: FACTION_RISK.get(n["faction"], 0) * n["strength"])
                    try_raid(t, foe["faction"], foe["strength"])

def bribe_cost(t):
    return 60 + t["raid_strength"] * 3

def bribe_raiders(x, y):
    t = territories[y][x]
    if t["owner"] != 1 or t["raid"] <= 0:
        notify("Nothing to bribe here.")
        return
    if t.get("invade"):
        notify("A kingdom's army cannot be bribed. Defend the land!")
        return
    cost = bribe_cost(t)
    if resources["Gold"] < cost:
        notify(f"Bribing the raiders costs {cost} gold.")
        return
    resources["Gold"] -= cost
    t["raid"] = 0.0
    log_event(f"{t['name']} paid raiders off ({cost} gold).", True)

def start_relief(x, y):
    t = territories[y][x]
    if main_battle_on(x, y):
        notify("You are already fighting for this land.")
        return
    if active_battles() and free_reserve() < 5:
        notify(f"Only {free_reserve()} free soldiers: your army is fighting elsewhere.")
        return
    if t["owner"] != 1 or t["raid"] <= 0:
        notify("No blockade to break there.")
        return
    if reserve_count() < 3 or resources["Food"] < 10:
        notify("Need at least 3 soldiers and 10 food.")
        return
    resources["Food"] -= 10
    start_battle(x, y, True)

# ---- mercenary and patrol contracts

EMPLOYERS = ["Lord Harwick", "Baron Teleth", "The Merchant Guild", "Count Orvane",
             "Duke Marrec", "The Salt Company", "Lady Ismera"]

def gen_contract():
    kind = random.choice(UNIT_ORDER)
    if random.random() < 0.6:
        n, rk = random.randint(4, 12), random.randint(2, 5)
        return {"type": "War lease", "employer": random.choice(EMPLOYERS), "kind": kind,
                "n": n, "rk": rk, "secs": random.randint(90, 180),
                "risk": round(random.uniform(0.15, 0.35), 2),
                "pay": int(n * (14 + rk * 10) * random.uniform(0.8, 1.2)), "ttl": 220.0}
    n, rk = random.randint(3, 8), random.randint(1, 3)
    return {"type": "Escort patrol", "employer": random.choice(EMPLOYERS), "kind": kind,
            "n": n, "rk": rk, "secs": random.randint(60, 120),
            "risk": round(random.uniform(0.05, 0.15), 2),
            "pay": int(n * (10 + rk * 6) * random.uniform(0.8, 1.2)), "ttl": 220.0}

def qualified(kind, rk):
    return sum(ranks[kind][r] for r in range(rk, 9))

def accept_contract(i):
    if i >= len(contracts):
        return
    c = contracts[i]
    if qualified(c["kind"], c["rk"]) < c["n"]:
        notify(f"Need {c['n']} {c['kind']} of Rank {c['rk']}+.")
        return
    if army_total() - c["n"] < 3:
        notify("That would leave the kingdom undefended.")
        return
    need, taken = c["n"], []
    for r in range(c["rk"], 9):
        k = min(need, ranks[c["kind"]][r])
        if k > 0:
            ranks[c["kind"]][r] -= k
            taken.append([r, k])
            need -= k
        if need <= 0:
            break
    sync_army()
    away.append({"type": c["type"], "employer": c["employer"], "kind": c["kind"],
                 "taken": taken, "left": float(c["secs"]), "total": float(c["secs"]),
                 "risk": c["risk"], "pay": c["pay"]})
    contracts.pop(i)
    notify(f"{c['n']} {c['kind']} leave for {c['employer']}.")

def resolve_contract(a):
    lost = back = promoted = 0
    for r, cnt in a["taken"]:
        for _ in range(cnt):
            p = a["risk"] * (0.65 if r >= 5 else 1.0)
            if random.random() < p:
                lost += 1
                continue
            nr = r
            if a["type"] == "War lease" and r < 6 and random.random() < 0.10:
                nr = r + 1
                promoted += 1
            ranks[a["kind"]][nr] += 1
            back += 1
    sync_army()
    resources["Gold"] += a["pay"]
    text = f"{a['employer']} paid {a['pay']} gold. {back} {a['kind']} returned"
    if lost:
        text += f", {lost} fell"
    if promoted:
        text += f", {promoted} promoted"
    if a["type"] == "War lease" and random.random() < 0.35 and used_capacity() < rack_capacity:
        loot = [n for n in ITEMS if ITEMS[n][1] <= tech_tier + 1]
        if loot:
            name = random.choice(loot)
            add_item(name, 1, random.randint(40, 80), "Captured")
            text += f"; loot: {name}"
    log_event(text + ".", True)

def update_contracts(dt):
    global contract_timer
    contract_timer += dt
    if contract_timer >= 25.0:
        contract_timer = 0.0
        if len(contracts) < 3:
            contracts.append(gen_contract())
    for c in contracts[:]:
        c["ttl"] -= dt
        if c["ttl"] <= 0:
            contracts.remove(c)
    for a in away[:]:
        a["left"] -= dt
        if a["left"] <= 0:
            away.remove(a)
            resolve_contract(a)

# ---- exports and wartime prices

PRICE_EVENTS = [("Weapons", 1.7, "War in the east: weapon prices soar!"),
                ("Armor", 1.7, "Border war: armor is in demand!"),
                ("Grain", 1.9, "Famine abroad: grain prices spike!"),
                ("Weapons", 0.7, "Peace treaty: weapon prices fall."),
                ("Armor", 0.75, "Glut of armor on the market.")]

def price_mult(cat):
    if price_event and price_event["kind"] == cat:
        return price_event["mult"]
    return 1.0

def item_category(name):
    slot = ITEMS.get(name, ("Primary Weapon",))[0]
    return "Armor" if slot in ("Body Armor", "Helmet", "Shield") else "Weapons"

def export_price(name):
    e = inventory.get(name)
    if not e or name not in ITEMS:
        return 0
    slot, tier, workshop, cost, secs, metal = ITEMS[name]
    base = sum(cost.values()) * 1.25 + 6 * tier
    q = {"Munition": 0.7, "Standard": 1.0, "Masterwork": 2.4}.get(e["quality"], 0.9)
    return max(1, int(base * q * (average_condition(name) / 100.0)
                      * price_mult(item_category(name))))

def sell_item(name, n=1):
    e = inventory.get(name)
    if not e:
        return 0
    n = min(n, e["count"])
    total = 0
    for _ in range(n):
        total += export_price(name)
        remove_item(name, 1)
    resources["Gold"] += total
    return total

def sell_food(n=20):
    n = min(n, max(0, resources["Food"] - 30))
    if n <= 0:
        notify("Keep at least 30 food in the stores.")
        return
    gold = int(n * 0.8 * price_mult("Grain"))
    resources["Food"] -= n
    resources["Gold"] += gold
    notify(f"Sold {n} food for {gold} gold.")

def update_prices(dt):
    global price_event, price_timer
    price_timer -= dt
    if price_event:
        price_event["left"] -= dt
        if price_event["left"] <= 0:
            price_event = None
            price_timer = random.uniform(80, 150)
            log_event("Market prices return to normal.")
    elif price_timer <= 0:
        kind, mult, text = random.choice(PRICE_EVENTS)
        price_event = {"kind": kind, "mult": mult, "left": random.uniform(80, 140),
                       "text": text}
        log_event(text, True)

def auto_export():
    for name in list(export_flags):
        e = inventory.get(name)
        if not e:
            continue
        surplus = e["count"] - quota_targets.get(name, 0)
        if surplus > 0:
            gold = sell_item(name, surplus)
            log_event(f"Exported {surplus} {name} for {gold} gold.")

_audit_t = [0.0]

def update_realm(dt):
    _audit_t[0] += dt
    if _audit_t[0] >= 5.0:
        _audit_t[0] = 0.0
        audit_duties()
    update_logistics(dt)
    update_contracts(dt)
    update_prices(dt)
    update_world(dt)
    duty_xp_tick(dt)
    training_ground_tick(dt)
    recruit_office_tick(dt)
    command_post_tick(dt)
    legion_tick(dt)
    update_pings(dt)

# -------------------- UPDATE 5.1: NAMED SOLDIERS, INJURY, WORLD WAR ----

SKIN_TONES = [(238, 205, 170), (222, 180, 140), (190, 140, 100), (150, 105, 75), (105, 70, 50)]
HAIR_TONES = [(30, 25, 20), (80, 55, 35), (140, 100, 55), (190, 160, 90), (125, 125, 125),
              (160, 60, 40)]
MALE_FIRST = ["Aldous", "Bram", "Cedric", "Dunstan", "Edric", "Fenn", "Garrick", "Hale",
              "Ivor", "Jory", "Kasimir", "Leofric", "Merrick", "Niall", "Osric", "Perrin",
              "Quill", "Roderic", "Soren", "Tobin", "Ulric", "Vance", "Wystan", "Yorick",
              "Anselm", "Bertram", "Corwin", "Doran", "Emmet", "Fergus", "Godric", "Hugh",
              "Ingram", "Jasper"]
FEMALE_FIRST = ["Alys", "Brenna", "Cora", "Dara", "Elspeth", "Freya", "Gwen", "Hilda",
                "Isolde", "Jessa", "Kara", "Liese", "Maren", "Nessa", "Orla", "Petra",
                "Rowan", "Sigrid", "Tilda", "Una", "Wren", "Ysolde", "Maeve", "Edda",
                "Thea", "Ingrid", "Aelfwyn", "Bryony", "Marian", "Lenna"]
FIRST_NAMES = MALE_FIRST + FEMALE_FIRST
LAST_NAMES = ["Ashdown", "Barrow", "Coldwater", "Dunmere", "Eastfold", "Fairweather",
              "Greywood", "Hartley", "Ironside", "Kettleby", "Longstride", "Marsh",
              "Northcott", "Oakheart", "Pike", "Ravenscar", "Stonebridge", "Thorne",
              "Underhill", "Vale", "Whitlock", "Yarrow", "Brightwater", "Crowe",
              "Danvers", "Elmsworth", "Foxley", "Gallow", "Holloway", "Redfern"]
roster = []
next_sid = 1
ROSTER_READY = False

def gen_name(sex=None):
    if sex is None:
        sex = "F" if random.random() < 0.4 else "M"
    return random.choice(FEMALE_FIRST if sex == "F" else MALE_FIRST) + " " + random.choice(LAST_NAMES)

# Bodies: sex and build change how a soldier is drawn (slimmer or broader, hair styles).
# 0.5.4: looks carry "sex" (M/F) and "build" (lean / average / broad). Styles 0-2 are the
# old ones; 3 = ponytail and 4 = braid are worn by women (2 is long loose hair).
BUILDS = ["lean", "average", "average", "broad"]
BUILD_SCALE = {"lean": 0.94, "average": 1.0, "broad": 1.1}

def make_look(sex=None):
    if sex is None:
        sex = "F" if random.random() < 0.4 else "M"
    if sex == "F":
        style = random.choice([1, 2, 3, 3, 4, 4])
        build = random.choice(["lean", "average", "average", "broad"])
    else:
        style = random.randrange(3)
        build = random.choice(BUILDS)
    return {"skin": random.randrange(len(SKIN_TONES)), "hair": random.randrange(len(HAIR_TONES)),
            "style": style, "beard": sex == "M" and random.random() < 0.35,
            "sex": sex, "build": build}

def look_sex(lk):
    return (lk or {}).get("sex", "M")

def fix_look(lk, name=""):
    # Upgrades a look saved by an older version: women are recognised by their first name.
    if lk is None:
        return lk
    if "sex" not in lk:
        words = name.replace("Lady", "Dame").split()
        fem = "Dame" in words or any(w in FEMALE_FIRST for w in words)
        lk["sex"] = "F" if fem else "M"
        if fem:
            lk["beard"] = False
    lk.setdefault("build", "average")
    return lk

def body_scale(lk):
    if not lk:
        return 1.0
    sc = BUILD_SCALE.get(lk.get("build", "average"), 1.0)
    return sc * (0.95 if lk.get("sex") == "F" else 1.0)

def new_soldier(kind, rank=0):
    global next_sid
    lk = make_look()
    s = {"id": next_sid, "name": gen_name(lk["sex"]), "look": lk, "kind": kind,
         "rank": rank, "kills": 0, "battles": 0, "inj": 0.0, "duty": "reserve",
         "sk": RANKS[rank][1], "di": RANKS[rank][2], "skxp": 0.0, "dixp": 0.0}
    next_sid += 1
    return s

def soldier_exp(s):
    return (s["rank"] * 1000 + s["kills"] * 10 + s["battles"], s["id"])

def sync_roster(dead_ids=()):
    # Keeps one named record per soldier. ranks[][] stays the source of counts.
    if dead_ids:
        gone = set(dead_ids)
        roster[:] = [s for s in roster if s["id"] not in gone]
    for kind in army:
        recs = [s for s in roster if s["kind"] == kind]
        total = sum(ranks[kind])
        if len(recs) > total:
            recs.sort(key=lambda s: (s["duty"] != "reserve", soldier_exp(s)))
            drop = set(id(s) for s in recs[:len(recs) - total])
            roster[:] = [s for s in roster if id(s) not in drop]
            recs = [s for s in roster if s["kind"] == kind]
        while len(recs) < total:
            s = new_soldier(kind, 0)
            roster.append(s)
            recs.append(s)
        recs.sort(key=soldier_exp)
        i = 0
        for r in range(9):
            for _ in range(ranks[kind][r]):
                recs[i]["rank"] = r
                i += 1

def soldier_title(s):
    t = RANK_SHORT[s["rank"]]
    return t

def soldier_label(s):
    return f"{s['name']}" + (" [M]" if s.get("mb") else "")

def heal_roster():
    rate = 1.5 + 0.7 * (blevels["Barracks"] + blevels["Town Hall"] + blevels["Town Garrison"]) \
        + 2.0 * blevels["Hospital"]
    rate *= 0.6 + 0.4 * support_level()
    for s in roster:
        if s["inj"] > 0:
            s["inj"] = max(0.0, s["inj"] - rate * depot_heal_bonus(s))

def injured_count(min_inj=1.0):
    return sum(1 for s in roster if s["inj"] >= min_inj)

def inj_status(inj):
    if inj < 1:
        return "Fit"
    if inj < 30:
        return "Bruised"
    if inj < 70:
        return "Wounded"
    return "Bedridden"

def civilians():
    return available_population()

def support_level():
    # How well civilians support the army: carriers, stretcher bearers, water.
    return clamp(civilians() / max(10.0, army_total() * 1.2), 0.0, 1.0)

def labor_mult():
    return clamp(civilians() / max(6.0, 0.25 * population_cap), 0.4, 1.0)

attack_share = 100                       # % of the free reserve sent to the next battle

def player_roster_entries(weight_hint=600, share=None):
    used = battle_ids_in_use()
    recs = [s for s in roster if s["duty"] == "reserve" and s["inj"] < 70 and s["id"] not in used]
    sh = attack_share if share is None else share
    if sh < 100 and len(recs) > 6:
        keep = []
        for kind in UNIT_ORDER:
            ks = sorted([s for s in recs if s["kind"] == kind], key=lambda s: (-s["rank"], s["inj"]))
            keep += ks[:int(math.ceil(len(ks) * sh / 100.0))]
        recs = keep
    return entries_from(recs, weight_hint)

def entries_from(recs, weight_hint=600):
    weight = 1                       # one soldier is always one unit; the field cap sends the rest in waves
    entries = []
    for kind in UNIT_ORDER:
        for rank in range(8, -1, -1):
            avail = [s for s in recs if s["kind"] == kind and s["rank"] == rank]
            avail.sort(key=lambda s: s["inj"])
            for i in range(0, len(avail), weight):
                grp = avail[i:i + weight]
                entries.append({"kind": kind, "rank": rank, "weight": len(grp), "kit": grp[0].get("mkit"),
                                "sids": [s["id"] for s in grp],
                                "name": grp[0]["name"] + (f" +{len(grp) - 1}" if len(grp) > 1 else ""),
                                "look": grp[0]["look"], "tint": MERC_TINT if grp[0].get("mb") else duty_tint(grp[0].get("duty", "reserve")),
                                "inj": sum(s["inj"] for s in grp) / float(len(grp)),
                                "skill": int(round(sum(eff_skill(s) for s in grp) / float(len(grp)))),
                                "disc": int(round(sum(eff_disc(s) for s in grp) / float(len(grp))))})
    return entries

def by_id(sid):
    for s in roster:
        if s["id"] == sid:
            return s
    return None

# ---- the war between kingdoms

HOUSES = {"Red March": (166, 62, 49), "Black Reach": (122, 48, 112)}
world_timer = 30.0

def kingdom_tiles():
    return [(x, y) for y in range(MAP_H) for x in range(MAP_W) if territories[y][x]["owner"] == 2]

def neighbours4(x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_W and 0 <= ny < MAP_H:
            yield nx, ny

def defence_strength():
    return (10 + 6 * blevels["Walls"] + 4 * blevels["Watchtower"] + 3 * blevels["Gatehouse"]
            + army_total() * 0.3)

def world_tick():
    elapsed = (year - 1) * 60 + year_timer
    if random.random() > 0.5:
        return
    tiles = kingdom_tiles()
    random.shuffle(tiles)
    acted = 0
    for (x, y) in tiles:
        if acted >= 1:
            break
        e = territories[y][x]
        if random.random() > 0.4:
            continue
        options = []
        for nx, ny in neighbours4(x, y):
            t = territories[ny][nx]
            if t["owner"] == 1 and (nx, ny) != CAPITAL and elapsed > 150 and t["raid"] <= 0 \
                    and not t.get("defending"):
                options.append((1.4, nx, ny))
            elif t["owner"] == 0:
                options.append((1.0, nx, ny))
            elif t["owner"] == 2 and t.get("house") != e.get("house"):
                options.append((0.8, nx, ny))
        if not options:
            continue
        pick = random.random() * sum(o[0] for o in options)
        for w, nx, ny in options:
            pick -= w
            if pick <= 0:
                break
        t = territories[ny][nx]
        acted += 1
        if t["owner"] == 1:
            t["raid"] = 45.0
            t["invade"] = True
            t["raid_faction"] = "Kingdom"
            t["raid_strength"] = int(clamp(e["strength"] * 0.9, 10, 48))
            t["raid_house"] = e.get("house", "Red March")
            log_event(f"{e['name']} marches on {t['name']}! Defend it within 45s.", True)
            guards_react_invasion(t, nx, ny)
            continue
        p = e["strength"] / (e["strength"] + t["strength"] * 1.15)
        was = t["faction"] if t["owner"] == 0 else t.get("house", "a rival house")
        if random.random() < p:
            t["owner"] = 2
            t["faction"] = "Kingdom"
            t["house"] = e.get("house", "Red March")
            t["strength"] = int(clamp((e["strength"] + t["strength"]) / 2 + 2, 10, 48))
            e["strength"] = max(8, e["strength"] - 3)
            t["stock"] = {k: 0.0 for k in RES_KEYS}
            log_event(f"{e['name']} seized {t['name']} from {was}.")
        else:
            e["strength"] = max(8, e["strength"] - 2)
            t["strength"] = max(8, t["strength"] - 1)
            log_event(f"{e['name']} was thrown back at {t['name']}.")
    # The kingdoms slowly grow stronger.
    for (x, y) in tiles:
        e = territories[y][x]
        if random.random() < 0.25 and e["strength"] < 48:
            e["strength"] += 1

def resolve_invasion(t):
    t["invade"] = False
    hold = defence_strength() / (defence_strength() + t["raid_strength"])
    if random.random() < hold:
        log_event(f"The garrison of {t['name']} held against the {t['raid_house']} army.", True)
        if mp["on"]:
            mp_invasion_resolved(t, False)
    else:
        if mp["on"]:
            mp_invasion_resolved(t, True)
        t["owner"] = 2
        t["faction"] = "Kingdom"
        t["house"] = t["raid_house"]
        t["strength"] = t["raid_strength"]
        t["stock"] = {k: 0.0 for k in RES_KEYS}
        clear_tile_ownership(t)
        for cv in convoys[:]:
            if [x for x in cv["path"] if territories[x[1]][x[0]] is t]:
                end_convoy(cv)
        log_event(f"{t['name']} has fallen to {t['raid_house']}!", True)

def update_world(dt):
    global world_timer
    if mp["on"]:
        return                       # rivals are other players and bots, not the old AI kingdoms
    world_timer -= dt
    if world_timer <= 0:
        world_timer = max(40.0, 75.0 - 3.0 * year)
        world_tick()

ROSTER_READY = True
sync_roster()

# -------------------- UPDATE 5.2: DUTIES, COMMANDERS, LEGIONS, PINGS ----

MISSIONS = ["Auto (all duties)", "Defend Territory", "Clear Factions", "Siege / Capture",
            "Raid / Blockade", "Escort / Reinforce"]
MISSION_NEEDS_TARGET = {"Siege / Capture": "hostile", "Raid / Blockade": "kingdom"}   # Defend and Escort cover every territory
CMD_FIRST = ["Aldwin", "Beric", "Corin", "Darius", "Edmund", "Fulk", "Gareth", "Hadrian",
             "Isembard", "Jorund", "Kenric", "Lothar", "Maelis", "Norbert", "Orwen", "Piers"]
CMD_TITLE = ["Sir", "Lord", "Captain", "Baron"]
CMD_TITLE_F = ["Lady", "Dame", "Captain"]
CMD_FIRST_F = ["Aelith", "Brienne", "Cassia", "Dorothea", "Eleanor", "Fiora", "Giselle", "Helene",
               "Isadora", "Juliane", "Katrin", "Lyra", "Matilda", "Nerys", "Odalys", "Philippa"]
CMD_TRAITS = ["Steady", "Ambitious", "Cautious", "Bold"]

hired = []          # hired commanders (the main commander is the `commander` dict)
candidates = []
next_cmd = 1
legions = []
next_legion = 1
pings = []
next_ping = 1
next_cv = 1
playtime = 0.0
sel_legion = None

# ---- duties

def reserve_list(min_health=0.0):
    return [s for s in roster if s["duty"] == "reserve" and s["inj"] < 70]

def reserve_count():
    return sum(1 for s in roster if s["duty"] == "reserve")

def duty_ids(duty):
    return [s["id"] for s in roster if s["duty"] == duty]

def duty_count(duty):
    return sum(1 for s in roster if s["duty"] == duty)

def assign_duty(duty, n, mode, kind=None):
    # Moves n healthy reserve soldiers onto a duty. Keeps 3 in reserve.
    n = min(n, reserve_count() - 3)
    if n <= 0:
        notify("Keep at least 3 soldiers in reserve.")
        return 0
    pool = [s for s in roster if s["duty"] == "reserve" and s["inj"] < 50
            and (kind is None or s["kind"] == kind)]
    if mode == "security":
        pool.sort(key=lambda s: (s["kind"] != "Cavalry", abs(s["rank"] - 2.5)))
    elif mode == "guard":
        pool.sort(key=lambda s: (s["kind"] not in ("Spearmen", "Archers"), s["rank"]))
    else:
        pool.sort(key=lambda s: -s["rank"])
    take = pool[:n]
    for s in take:
        s["duty"] = duty
    if not take:
        notify("No fit soldiers of that kind are in reserve.")
    return len(take)

def release_duty(duty, n=None):
    ids = [s for s in roster if s["duty"] == duty]
    ids.sort(key=lambda s: s["rank"])
    if n is not None:
        ids = ids[:n]
    for s in ids:
        s["duty"] = "reserve"
    return len(ids)

def tile_key(prefix, x, y):
    return f"{prefix}:{x},{y}"

def guard_ids(x, y):
    ids = duty_ids(tile_key("grd", x, y))
    for L in legions:
        if L["mission"] in ("Escort / Reinforce", "Defend Territory") and L["pos"] == [x, y]:
            ids += duty_ids("leg:%d" % L["id"])
    return ids

def force_value(ids):
    v = 0.0
    for sid in ids:
        s = by_id(sid)
        if s and s["inj"] < 70:
            v += (1.0 + 0.45 * RANKS[s["rank"]][1]) * (1.0 - 0.4 * s["inj"] / 100.0)
    return v

def enemy_value(strength, count=None):
    n = count if count else enemy_force_size({"strength": strength})
    return n * (1.0 + 0.45 * clamp(strength / 9.0, 1, 8))

def progress_mult():
    owned = sum(1 for row in territories for t in row if t["owner"] == 1)
    return min(2.0, 1.0 + 0.06 * max(0, owned - 1) + 0.03 * max(0, year - 1))

# ---- commanders

def gen_candidate():
    global next_cmd
    lvl = int(clamp(random.choice([1, 1, 2, 2, 3, 4, 5, 6]) + (year - 1) // 4, 1, 8))
    fem = random.random() < 0.4
    c = {"id": next_cmd, "name": random.choice(CMD_TITLE_F if fem else CMD_TITLE) + " "
         + random.choice(CMD_FIRST_F if fem else CMD_FIRST)
         + " " + random.choice(LAST_NAMES), "level": lvl, "xp": 0,
         "loyalty": random.randint(35, 95), "trait": random.choice(CMD_TRAITS),
         "style": random.choice(STYLE_LIST),
         "look": make_look("F" if fem else "M")}
    next_cmd += 1
    c["cost"] = 120 + 110 * lvl + (c["loyalty"] - 50)
    return c

def refresh_candidates():
    candidates[:] = [gen_candidate() for _ in range(3)]

def cmd_by_id(cid):
    for c in hired:
        if c["id"] == cid:
            return c
    return None

def hire_commander(i):
    if i >= len(candidates):
        return
    c = candidates[i]
    if resources["Gold"] < c["cost"]:
        notify(f"Hiring {c['name']} costs {c['cost']} gold.")
        return
    if len(hired) >= 4:
        notify("You can retain at most 4 hired commanders.")
        return
    resources["Gold"] -= c["cost"]
    hired.append(c)
    candidates.pop(i)
    notify(f"{c['name']} joins your service.")

def dismiss_commander(cid):
    for L in legions:
        if L["cmd"] == cid:
            L["cmd"] = None
    hired[:] = [c for c in hired if c["id"] != cid]

def free_commanders():
    used = set(L["cmd"] for L in legions)
    return [c for c in hired if c["id"] not in used]

def legion_T(L):
    c = cmd_by_id(L["cmd"]) if L["cmd"] else None
    return c["level"] if c else 1

def commander_xp(c, gain):
    c["xp"] += gain
    while c["level"] < 10 and c["xp"] >= 3 * c["level"]:
        c["xp"] -= 3 * c["level"]
        c["level"] += 1
        log_event(f"{c['name']} reaches level {c['level']}.")

# ---- legions

def new_legion():
    global next_legion, sel_legion
    if len(legions) >= 4:
        notify("You can field at most 4 legions.")
        return
    L = {"id": next_legion, "name": ["Northern Vanguard", "Iron Legion", "Ember Guard",
                                      "Silver Spears"][(next_legion - 1) % 4],
         "cmd": None, "mission": "Auto (all duties)", "target": list(CAPITAL),
         "pos": list(CAPITAL), "timer": 20.0, "status": "Idle", "stance": "BALANCED",
         "ready": False, "done": 0}
    next_legion += 1
    legions.append(L)
    sel_legion = L["id"]

def legion_by_id(i):
    for L in legions:
        if L["id"] == i:
            return L
    return None

def disband_legion(L):
    release_duty("leg:%d" % L["id"])
    legions.remove(L)

def mission_targets(mission):
    kind = MISSION_NEEDS_TARGET.get(mission)
    out = []
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if kind == "own" and t["owner"] == 1:
                out.append([x, y])
            elif kind == "hostile" and t["owner"] != 1 and adjacent_to_kingdom(x, y):
                out.append([x, y])
            elif kind == "kingdom" and t["owner"] == 2 and adjacent_to_kingdom(x, y):
                out.append([x, y])
    return out

def cycle_target(L):
    opts = mission_targets(L["mission"])
    if not opts:
        L["status"] = "No valid target"
        return
    cur = L["target"]
    chain = [None] + opts                                  # None = the legion picks the best target itself
    i = chain.index(cur) if cur in chain else 0
    L["target"] = chain[(i + 1) % len(chain)]

def cycle_mission(L):
    set_mission(L, MISSIONS[(MISSIONS.index(L["mission"]) + 1) % len(MISSIONS)])

def set_mission(L, name):
    if name not in MISSIONS:
        return
    L["mission"] = name
    L["timer"] = min(L.get("timer", 0.0), 6.0)
    L["status"] = "New orders: " + name
    if name in MISSION_NEEDS_TARGET:
        opts = mission_targets(name)
        if L.get("target") not in opts:
            L["target"] = None                              # AUTO target: the best one in reach
    else:
        L["target"] = None                                  # covers all territories

def legion_need_tile(L):
    # the own territory that needs this legion most right now
    best, bs = None, -1.0
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] != 1:
                continue
            s = 1.0 + (0.5 if (x, y) == CAPITAL else 0.0)
            if t.get("raid", 0) > 0 or t.get("defending") or t.get("raid_strength"):
                s += 60.0
            if adjacent_to_hostile(x, y):
                s += 12.0
            s -= 0.4 * (abs(L["pos"][0] - x) + abs(L["pos"][1] - y))
            if s > bs:
                best, bs = [x, y], s
    return best or list(CAPITAL)

def adjacent_to_hostile(x, y):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_W and 0 <= ny < MAP_H and territories[ny][nx]["owner"] != 1:
            return True
    return False

def legion_auto_target(mission):
    best = None
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if not adjacent_to_kingdom(x, y):
                continue
            if mission == "Raid / Blockade" and t["owner"] != 2:
                continue
            if mission == "Siege / Capture" and t["owner"] == 1:
                continue
            if best is None or t["strength"] < best[0]:
                best = (t["strength"], [x, y])
    return best[1] if best else None

def cycle_legion_commander(L):
    opts = [None] + [c["id"] for c in hired if c["id"] not in set(
        o["cmd"] for o in legions if o is not L)]
    cur = L["cmd"] if L["cmd"] in opts else None
    L["cmd"] = opts[(opts.index(cur) + 1) % len(opts)]

def legion_tick(dt):
    for L in legions:
        L["timer"] -= dt
        if L["timer"] > 0:
            continue
        auto = L["mission"] == "Auto (all duties)"
        L["timer"] = 20.0 if auto else 40.0
        L["ready"] = False
        ids = [i for i in duty_ids("leg:%d" % L["id"]) if by_id(i)["inj"] < 70]
        if len(ids) < 5:
            L["status"] = "Too few fit soldiers"
            continue
        upkeep = int(len(ids) * 0.8 * (1.0 - depot_discount(L)) * (0.5 if auto else 1.0))
        if resources["Gold"] < upkeep:
            L["status"] = "Unpaid, waiting for gold"
            continue
        resources["Gold"] -= upkeep
        mission = L["mission"]
        c = cmd_by_id(L["cmd"]) if L["cmd"] else None
        if c and c["loyalty"] < 60 and random.random() < (60 - c["loyalty"]) / 100.0 + 0.1:
            mission = "Clear Factions"
            log_event(f"{c['name']} ignores orders and chases glory!")
        if mission == "Auto (all duties)":
            auto_legion_tick(L, ids)
            continue
        if mission in ("Defend Territory", "Escort / Reinforce"):
            L["pos"] = legion_need_tile(L)
            L["status"] = "Covering all territories, at " + territories[L["pos"][1]][L["pos"][0]]["name"]
            continue
        target = None
        if mission == "Clear Factions":
            cands = [(territories[y][x]["strength"], x, y) for y in range(MAP_H) for x in range(MAP_W)
                     if territories[y][x]["owner"] == 0 and adjacent_to_kingdom(x, y)]
            cands.sort()
            if cands:
                target = cands[0][1:]
        elif mission in ("Siege / Capture", "Raid / Blockade"):
            tg = L["target"] or legion_auto_target(mission)
            if tg:
                t = territories[tg[1]][tg[0]]
                ok = t["owner"] == 2 if mission == "Raid / Blockade" else t["owner"] != 1
                if ok and adjacent_to_kingdom(*tg):
                    target = list(tg)
        if not target:
            L["status"] = "No target in reach"
            continue
        t = territories[target[1]][target[0]]
        if force_value(ids) < 0.75 * enemy_value(t["strength"]):
            L["status"] = f"Too weak to attack {t['name']}"
            continue
        if (any(p["scn"].get("legion") == L["id"] for p in pings) or any((j.get("scn") or {}).get("legion") == L["id"] for j in fast_jobs)):
            continue
        L["status"] = f"Marching on {t['name']}"
        queue_scenario({"kind": "legion", "legion": L["id"], "mission": mission,
                        "ids": ids, "T": legion_T(L), "cmd_name": c["name"] if c else "Sergeant",
                        "tile": target, "enemy": {"strength": t["strength"], "faction": t["faction"]},
                        "style": c.get("style") if c else None,
                        "name": t["name"], "text": f"{L['name']} attacks {t['name']}"})

# ---- scenario battles and pings

def queue_scenario(scn):
    global next_ping
    if len(pings) >= 6:
        resolve_ping(pings[0])
    p = {"id": next_ping, "kind": scn["kind"], "text": scn["text"], "tile": scn["tile"],
         "left": 45.0 + settle_warning(scn["tile"][0], scn["tile"][1]), "scn": scn}
    next_ping += 1
    pings.append(p)
    notify("PING: " + scn["text"], 4.0)

def ping_by_id(i):
    for p in pings:
        if p["id"] == i:
            return p
    return None

def resolve_ping(p):
    if p in pings:
        pings.remove(p)
    b = start_battle(p["tile"][0], p["tile"][1], False, p["scn"], True)
    if b is None:
        return
    run_fast_async(b, finalize_scenario)

def view_ping(i):
    global state, battle
    p = ping_by_id(i)
    if p is None:
        return
    if battle is not None and battle["result"] is not None:
        battle = None                              # an old result nobody dismissed
    pings.remove(p)
    start_battle(p["tile"][0], p["tile"][1], False, p["scn"], False)
    if battle is None:                             # nobody fit to fight: settle it quietly
        hb = start_battle(p["tile"][0], p["tile"][1], False, p["scn"], True)
        if hb is not None:
            run_fast_async(hb, finalize_scenario)
        else:
            resolve_scenario(p["scn"], False, {"headless": True, "outcome": "DEFEAT"}, [])
        notify("Your guards were too wounded to take the field.", 4.0)

def update_pings(dt):
    if state in ("BATTLE", "DEPLOY", "HELP", "MENU", "SETTINGS", "MODS", "BSET"):
        return                                     # never let a ping expire while the player can't tap it
    for p in pings[:]:
        p["left"] -= dt
        if p["left"] <= 0:
            resolve_ping(p)

def scenario_for_tile(kind, x, y, strength, faction, text, extra=None, T=2):
    busy = busy_ids()
    healthy = [i for i in guard_ids(x, y) if i not in busy and by_id(i) and by_id(i)["inj"] < 70]
    healthy, T2, helpers = legion_help(healthy, strength, x, y)
    T = max(T, T2)
    if len(healthy) < 3:
        return None
    if helpers:
        text += f" ({helpers[0]['name']} rides to help)"
    scn = {"kind": kind, "ids": healthy, "T": T, "cmd_name": "Guard Captain", "tile": [x, y],
           "enemy": {"strength": strength, "faction": faction}, "name": territories[y][x]["name"],
           "text": text}
    if extra:
        scn.update(extra)
    return scn

def patrol_factor(x, y):
    n = duty_count(tile_key("grd", x, y)) if territories[y][x].get("guard_mode") == "PATROL" else 0
    return max(0.2, 1.0 - 0.02 * n)

def try_raid(t, faction, strength):
    # Guards fight the raiders first; only a lost fight lets the blockade stand.
    x, y = next((x, y) for y in range(MAP_H) for x in range(MAP_W) if territories[y][x] is t)
    if not t.get("defending"):
        scn = scenario_for_tile("blockade", x, y, strength, faction,
                                f"{faction} raiders attack {t['name']}",
                                {"raid_strength": strength})
        if scn:
            t["defending"] = True
            queue_scenario(scn)
            return
    elif t.get("defending"):
        return
    set_raid(t, faction, strength)

def guards_react_invasion(t, x, y):
    if t.get("defending"):
        return
    busy = busy_ids()
    ids = [i for i in guard_ids(x, y) if i not in busy]
    # Legions on a Defend mission within three tiles ride to the rescue.
    for L in legions:
        if L["mission"] == "Defend Territory":
            ids += [i for i in duty_ids("leg:%d" % L["id"]) if i not in ids and i not in busy]
    healthy = [i for i in ids if by_id(i) and by_id(i)["inj"] < 70]
    # Auto legions defend every territory.
    healthy, T2, helpers = legion_help(healthy, t["raid_strength"], x, y)
    if len(healthy) < 3:
        return
    T = max([legion_T(L) for L in legions if L["mission"] == "Defend Territory"] + [T2, 2])
    scn = {"kind": "invasion", "ids": healthy, "T": T, "cmd_name": "Defence Captain",
           "tile": [x, y], "enemy": {"strength": t["raid_strength"], "faction": "Kingdom"},
           "name": t["name"], "text": f"{t['raid_house']} army attacks {t['name']}"
           + (f" ({helpers[0]['name']} rides to help)" if helpers else "")}
    t["defending"] = True
    queue_scenario(scn)

def resolve_scenario(scn, victory, b, rewards):
    kind = scn["kind"]
    x, y = scn["tile"]
    t = territories[y][x]
    if kind == "ambush":
        cv = next((c for c in convoys if c.get("id") == scn["cv_id"]), None)
        if cv is not None:
            cv["hold"] = False
            f = 0.92 if victory else 0.45
            for k in cv["cargo"]:
                cv["cargo"][k] = int(cv["cargo"][k] * f)
            rewards.append("The convoy rolls on." if victory else "The convoy was plundered.")
            if not victory and t["owner"] == 1 and (x, y) != CAPITAL and t["raid"] <= 0 \
                    and raided_count() < 3 and random.random() < 0.35:
                set_raid(t, scn["enemy"]["faction"], scn["enemy"]["strength"])
    elif kind == "blockade":
        t["defending"] = False
        if victory:
            rewards.append(f"The guards of {t['name']} drove the raiders off.")
            log_event(f"Guards at {t['name']} repelled raiders.", True)
        else:
            set_raid(t, scn["enemy"]["faction"], scn["enemy"]["strength"])
    elif kind == "invasion":
        t["defending"] = False
        if victory and t["owner"] == 1 and t.get("invade"):
            t["raid"] = 0.0
            t["invade"] = False
            rewards.append(f"The invasion of {t['name']} was crushed.")
            log_event(f"{t['name']} held against {t['raid_house']}!", True)
    elif kind == "legion":
        L = legion_by_id(scn["legion"])
        mission = scn["mission"]
        c = cmd_by_id(L["cmd"]) if L and L["cmd"] else None
        if mission == "Relieve":
            t["defending"] = False
            if victory:
                t["raid"] = 0.0
                t["invade"] = False
                g = int(30 + t["raid_strength"] * 2)
                resources["Gold"] += g
                rewards.append(f"{t['name']} relieved: +{g} gold from the enemy camp.")
                log_event(f"{L['name'] if L else 'A legion'} relieved {t['name']}.", True)
            if c:
                commander_xp(c, 2 if victory else 1)
            return rewards
        if victory:
            if mission == "Raid / Blockade":
                g = int(30 + t["strength"] * 2)
                resources["Gold"] += g
                t["strength"] = max(8, t["strength"] - 6)
                rewards.append(f"Raided {t['name']}: +{g} gold.")
            elif t["owner"] != 1:
                t["owner"] = 1
                t["faction"] = "Realm"
                t["raid"] = 0.0
                sup = seed_supplies(t)
                g = int(t["gold"] * 1.5)
                resources["Gold"] += g
                rewards.append(f"{t['name']} captured: +{g} gold.")
                rewards.append(sup)
                log_event(f"{L['name'] if L else 'A legion'} captured {t['name']}.", True)
            if c:
                commander_xp(c, 2)
        elif c:
            commander_xp(c, 1)
    return rewards

def finalize_scenario(b):
    global battle_report, ROSTER_READY
    if b["result"] is not None:
        return
    scn = b["scn"]
    victory = b["outcome"] == "VICTORY"
    S = b.get("support", 0.0)
    dead_ids, wounded, rewards = [], 0, []
    friendly_dead = {k: 0 for k in army}
    ROSTER_READY = False
    for u in b["units"]:
        if u.side != "player" or u.support:
            continue
        for sid in u.sids:
            s = by_id(sid)
            if s is None:
                continue
            s["battles"] += 1
            s["kills"] += u.kills // max(1, len(u.sids))
            if u.dead:
                if random.random() < 0.15 + 0.25 * S:
                    s["inj"] = min(100.0, 80.0 + random.random() * 15)
                    wounded += 1
                else:
                    dead_ids.append(sid)
            else:
                loss = 1.0 - clamp(u.hp / max(1.0, u.maxhp), 0.0, 1.0)
                s["inj"] = min(100.0, s["inj"] + loss * 75.0 * random.uniform(0.6, 1.2))
    for sid in dead_ids:
        s = by_id(sid)
        if s:
            friendly_dead[s["kind"]] += 1
            ranks[s["kind"]][s["rank"]] = max(0, ranks[s["kind"]][s["rank"]] - 1)
    grant_battle_xp(b, victory, rewards)
    gone = set(dead_ids)
    roster[:] = [s for s in roster if s["id"] not in gone]
    ROSTER_READY = True
    sync_army()
    if dead_ids:
        rewards.append(f"{len(dead_ids)} soldiers died.")
    if wounded:
        rewards.append(f"{wounded} soldiers were pulled from the field alive.")
    resolve_scenario(scn, victory, b, rewards)
    b["result"] = {"outcome": b["outcome"], "name": scn["name"], "friendly_dead": friendly_dead,
                   "enemy_dead": dict(b["dead"]["enemy"]), "survivors": brought_survivors(b, friendly_dead),
                   "rewards": rewards, "gear": [], "time": b["t"]}
    if not b.get("headless"):
        battle_report = b["result"]
    else:
        log_event(f"{scn['text']}: {b['outcome'].lower()}.")

def new_cv_id():
    global next_cv
    next_cv += 1
    return next_cv
tutorial_done = {}
# -------------------- UPDATE 0.5.4: SETTLEMENTS, CONVOY ESCORTS, SUPPLIES, AUTO LEGIONS ----

# ---- settlements: one per owned territory, manned by that territory's guards

SETTLE_TYPES = ["Watch Post", "Fort", "Village", "Supply Depot"]
SETTLE_SHORT = {"Watch Post": "More warning, safer roads, archers shoot farther.",
                "Fort": "Defenders get cover and +7% toughness per level.",
                "Village": "+20% rent per level; defenders fight among houses.",
                "Supply Depot": "Bigger stock, faster healing, cheaper legions here."}
SETTLE_INFO = {
    "Watch Post": {"cost": {"Wood": 40, "Stone": 20}, "max": 3,
                   "desc": "Sentries give +15 s of warning per level, cut ambush risk on nearby roads and "
                           "let guards' archers shoot farther."},
    "Fort": {"cost": {"Wood": 80, "Stone": 70, "Gold": 40}, "max": 3,
             "desc": "Palisade and towers: defenders fight behind cover and are tougher (+7% per level)."},
    "Village": {"cost": {"Wood": 70, "Stone": 20, "Gold": 30}, "max": 3,
                "desc": "Homes and barns: +20% rent per level and defenders fight among the houses."},
    "Supply Depot": {"cost": {"Wood": 60, "Stone": 40, "Gold": 30}, "max": 3,
                     "desc": "Stores captured supplies (bigger stock), heals guards faster and cuts "
                             "upkeep of legions stationed here."},
}
settle_pick = "Watch Post"

def settle_cost(kind, level):
    return {k: v * level for k, v in SETTLE_INFO[kind]["cost"].items()}

def settle_at(x, y):
    t = territories[y][x]
    s = t.get("settle")
    if s and t["owner"] == 1 and s.get("type") in SETTLE_INFO:
        return s
    return None

def settle_manning(x, y):
    # Guards turn a settlement into a tactical advantage. Empty, it gives 35% of its effect.
    g = duty_count(tile_key("grd", x, y))
    man = 0.35 + 0.65 * clamp(g / 8.0, 0.0, 1.0)
    if territories[y][x].get("guard_mode") == "GARRISON":
        man *= 1.2
    return man

def settle_effect(x, y, kind):
    # Strength 0..~3.6 of a settlement of this kind at this tile (level times manning).
    s = settle_at(x, y)
    if not s or s["type"] != kind:
        return 0.0
    return s["level"] * settle_manning(x, y)

def settle_warning(x, y):
    return 15.0 * settle_effect(x, y, "Watch Post")

def settle_route_factor(x, y):
    # Convoys are safer on and next to a watch post or fort.
    f = 1.0
    for dx, dy, w in ((0, 0, 1.0), (1, 0, 0.5), (-1, 0, 0.5), (0, 1, 0.5), (0, -1, 0.5)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < MAP_W and 0 <= ny < MAP_H:
            f -= w * (0.05 * settle_effect(nx, ny, "Watch Post") + 0.03 * settle_effect(nx, ny, "Fort"))
    return clamp(f, 0.5, 1.0)

def settle_battle_mods(x, y):
    # (toughness multiplier, damage multiplier, archer range multiplier) for defenders.
    hp = dmg = rng = 1.0
    if settle_at(x, y):
        hp += 0.07 * settle_effect(x, y, "Fort") + 0.03 * settle_effect(x, y, "Village") \
            + 0.02 * settle_effect(x, y, "Watch Post")
        dmg += 0.03 * settle_effect(x, y, "Watch Post") + 0.02 * settle_effect(x, y, "Fort")
        rng += 0.06 * settle_effect(x, y, "Watch Post")
    return hp, dmg, rng

def settle_rent_mult(x, y):
    s = settle_at(x, y)
    return 1.0 + 0.2 * s["level"] if s and s["type"] == "Village" else 1.0

def settle_stock_cap(x, y):
    s = settle_at(x, y)
    return 150.0 + (75.0 * s["level"] if s and s["type"] == "Supply Depot" else 0.0)

def settle_label(t):
    s = t.get("settle")
    return f"{s['type']} L{s['level']}" if s else "none"

def build_settlement(x, y, kind):
    t = territories[y][x]
    if t["owner"] != 1 or (x, y) == CAPITAL:
        notify("Settlements go on your captured territories.")
        return False
    if t["raid"] > 0:
        notify("Break the blockade first.")
        return False
    s = t.get("settle")
    if s and s["type"] == kind:
        if s["level"] >= SETTLE_INFO[kind]["max"]:
            notify(f"{kind} is already at its maximum level.")
            return False
        lvl = s["level"] + 1
    elif s:
        notify("Raze the old settlement first.")
        return False
    else:
        lvl = 1
    cost = settle_cost(kind, lvl)
    if not can_pay(cost):
        notify("Need " + cost_text(cost) + ".")
        return False
    pay(cost)
    t["settle"] = {"type": kind, "level": lvl}
    notify(f"{kind} {'built' if lvl == 1 else 'upgraded to level ' + str(lvl)} at {t['name']}.")
    if lvl == 1:
        tutorial_done["settle"] = True
    return True

def raze_settlement(x, y):
    t = territories[y][x]
    if t.get("settle"):
        t["settle"] = None
        notify(f"The settlement at {t['name']} was torn down.")

def settle_button(key):
    global settle_pick
    if key.startswith("STL_PICK_"):
        settle_pick = key[9:]
        return True
    if key in ("STL_BUILD", "STL_UP", "STL_RAZE"):
        x, y = selected_tile
        if key == "STL_BUILD":
            build_settlement(x, y, settle_pick)
        elif key == "STL_UP":
            s = territories[y][x].get("settle")
            if s:
                build_settlement(x, y, s["type"])
        else:
            raze_settlement(x, y)
        return True
    return False

# ---- supplies that come with captured land

def seed_supplies(t):
    # A captured territory arrives with its own stores; the first convoy carries them home.
    st = t["strength"]
    res = t.get("res", "Wood")
    sup = {"Food": int(18 + t["food"] * 0.9), "Gold": int(8 + t["gold"] * 0.6),
           res: int(16 + st * 0.6)}
    t["stock"] = {k: 0.0 for k in RES_KEYS}
    for k, v in sup.items():
        t["stock"][k] = float(min(150, t["stock"].get(k, 0.0) + v))
    t["supplied"] = True
    return "Supplies seized (a convoy will bring them): " + ", ".join(f"{v} {k.lower()}" for k, v in sup.items())

def clear_tile_ownership(t):
    # Called when a territory leaves your hands: its settlement and posts go with it.
    t["settle"] = None
    t["defending"] = False

# ---- soldiers on duty: audit so no soldier is ever stuck on a post that no longer exists

def audit_duties():
    live_cv = set(cv.get("id") for cv in convoys)
    live_leg = set(L["id"] for L in legions)
    for row in territories:
        for t in row:
            if t["owner"] != 1 and t.get("settle"):
                clear_tile_ownership(t)
    for s in roster:
        d = s["duty"]
        if d == "reserve":
            continue
        kind, _, arg = d.partition(":")
        ok = True
        if kind == "sec":
            ok = False                       # 0.5.3 territory squads became per-convoy escorts
        elif kind == "esc":
            ok = arg.isdigit() and int(arg) in live_cv
        elif kind == "grd":
            try:
                x, y = [int(v) for v in arg.split(",")]
                ok = territories[y][x]["owner"] == 1
            except Exception:
                ok = False
        elif kind == "leg":
            ok = arg.isdigit() and int(arg) in live_leg
        elif kind == "qrf":
            ok = True                        # the quick reaction force is a permanent duty
        else:
            ok = False
        if not ok:
            s["duty"] = "reserve"

def busy_ids():
    # Soldiers already committed to a pending or running scenario fight there only.
    out = set()
    for p in pings:
        out.update(p["scn"].get("ids", []))
    out.update(battle_ids_in_use())
    return out

# ---- per-convoy escort squads

ESCORT_SIZES = [0, 5, 10, 15, 20]
escort_size = 5
ESC_KEEP = 5                                # reserve soldiers that never leave with a convoy

def esc_duty(cv):
    if "id" not in cv:
        cv["id"] = new_cv_id()
    return "esc:%d" % cv["id"]

def escort_ids(cv, fit_only=True):
    ids = duty_ids(esc_duty(cv))
    if fit_only:
        ids = [i for i in ids if by_id(i) and by_id(i)["inj"] < 70]
    return ids

def take_escort(cv, n, notify_fail=False):
    # Moves up to n fit reserve soldiers (fast riders and Rank 2-3 first) onto this convoy.
    n = min(n, reserve_count() - ESC_KEEP)
    if n <= 0:
        if notify_fail:
            notify(f"Keep at least {ESC_KEEP} soldiers at home.")
        return 0
    pool = [s for s in roster if s["duty"] == "reserve" and s["inj"] < 50]
    pool.sort(key=lambda s: (s["kind"] != "Cavalry", abs(s["rank"] - 2.5)))
    take = pool[:n]
    for s in take:
        s["duty"] = esc_duty(cv)
    return len(take)

def drop_escort(cv, n=None):
    ids = [s for s in roster if s["duty"] == esc_duty(cv)]
    if n is not None:
        ids = ids[:n]
    for s in ids:
        s["duty"] = "reserve"
    return len(ids)

def end_convoy(cv):
    drop_escort(cv)
    if cv in convoys:
        convoys.remove(cv)

def cv_label(cv):
    sx, sy = cv["src"]
    return f"Convoy {cv['id']} from {territories[sy][sx]['name'][:10]}"

def cv_pos_name(cv):
    i = min(cv["i"], len(cv["path"]) - 1)
    x, y = cv["path"][i]
    return territories[y][x]["name"][:10]

# ---- automatic legions

AUTO = "Auto (all duties)"
STANCES = ["DEFENSIVE", "BALANCED", "AGGRESSIVE"]

def auto_legions():
    return [L for L in legions if L["mission"] == AUTO]

def legion_cover():
    # Ready Auto legions patrol every road: fewer ambushes everywhere.
    n = sum(1 for L in auto_legions() if L.get("ready"))
    return 1.0 - min(0.3, 0.08 * n)

def legion_help(ids, strength, x, y, faction_note=""):
    # Auto legions respond anywhere. They join the fight when the local force is not clearly enough.
    # Returns (ids, T, helpers).
    T = 2
    helpers = []
    need = 1.15 * enemy_value(strength)
    busy = busy_ids()
    if force_value(ids) >= need:
        return ids, T, helpers
    ids = list(ids)
    for L in sorted(auto_legions(), key=lambda L: abs(L["pos"][0] - x) + abs(L["pos"][1] - y)):
        if not L.get("ready"):
            continue
        add = [i for i in duty_ids("leg:%d" % L["id"])
               if i not in ids and i not in busy and by_id(i) and by_id(i)["inj"] < 70]
        if len(add) < 3:
            continue
        ids += add
        helpers.append(L)
        T = max(T, legion_T(L))
        L["pos"] = [x, y]
        L["status"] = f"Fighting at {territories[y][x]['name']}"
        L["done"] = L.get("done", 0) + 1
        if force_value(ids) >= need:
            break
    return ids, T, helpers

def legion_unit_ids(L):
    return [i for i in duty_ids("leg:%d" % L["id"]) if by_id(i) and by_id(i)["inj"] < 70]

def exposed_tiles():
    out = []
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] == 1 and (x, y) != CAPITAL:
                out.append((route_risk(x, y, 0) + (0.3 if t["raid"] > 0 else 0.0), x, y))
    out.sort(reverse=True)
    return out

def auto_legion_tick(L, ids):
    # Priorities: 1 relieve blockades and invasions, 2 stay ready to answer ambushes and raids anywhere,
    # 3 (stance) clear nearby free land and raid rival kingdoms, 4 sit on the most exposed road.
    stance = L.get("stance", "BALANCED")
    busy = busy_ids()
    fit = [i for i in ids if i not in busy]
    c = cmd_by_id(L["cmd"]) if L["cmd"] else None
    L["ready"] = True
    blocked = [(territories[y][x]["raid_strength"], x, y) for y in range(MAP_H) for x in range(MAP_W)
               if territories[y][x]["owner"] == 1 and territories[y][x]["raid"] > 0
               and not territories[y][x].get("defending")]
    blocked.sort(reverse=True)
    for stn, x, y in blocked:
        t = territories[y][x]
        fac = "Kingdom" if t.get("invade") else t["raid_faction"]
        if len(fit) < 3:
            break
        if force_value(fit) < 0.75 * enemy_value(stn):
            L["status"] = f"Too weak to relieve {t['name']}"
            continue
        if (any(p["scn"].get("legion") == L["id"] for p in pings) or any((j.get("scn") or {}).get("legion") == L["id"] for j in fast_jobs)):
            break
        t["defending"] = True
        L["status"] = f"Relieving {t['name']}"
        L["pos"] = [x, y]
        queue_scenario({"kind": "legion", "legion": L["id"], "mission": "Relieve",
                        "ids": list(fit), "T": legion_T(L), "cmd_name": c["name"] if c else "Sergeant",
                        "tile": [x, y], "enemy": {"strength": stn, "faction": fac},
                        "style": c.get("style") if c else None, "name": t["name"],
                        "text": f"{L['name']} marches to break the {'invasion' if t.get('invade') else 'blockade'} at {t['name']}"})
        return
    if stance != "DEFENSIVE" and len(fit) >= 5 and not (any(p["scn"].get("legion") == L["id"] for p in pings) or any((j.get("scn") or {}).get("legion") == L["id"] for j in fast_jobs)):
        target = None
        edge = 1.25 if stance == "BALANCED" else 1.0
        cands = []
        for y in range(MAP_H):
            for x in range(MAP_W):
                t = territories[y][x]
                if not adjacent_to_kingdom(x, y) or t["owner"] == 1:
                    continue
                if t["owner"] == 0:
                    cands.append((t["strength"], x, y, "Clear Factions"))
                elif stance == "AGGRESSIVE":
                    cands.append((t["strength"] + 4, x, y, "Raid / Blockade"))
        cands.sort()
        for stn, x, y, mission in cands:
            t = territories[y][x]
            if force_value(fit) >= edge * enemy_value(t["strength"]):
                target = (x, y, mission)
                break
        if target:
            x, y, mission = target
            t = territories[y][x]
            L["status"] = f"Marching on {t['name']}"
            queue_scenario({"kind": "legion", "legion": L["id"], "mission": mission,
                            "ids": list(fit), "T": legion_T(L), "cmd_name": c["name"] if c else "Sergeant",
                            "tile": [x, y], "enemy": {"strength": t["strength"], "faction": t["faction"]},
                            "style": c.get("style") if c else None, "name": t["name"],
                            "text": f"{L['name']} attacks {t['name']}"})
            return
    ex = exposed_tiles()
    if ex:
        # Spread out: every legion takes its own post instead of all sitting on the riskiest road.
        def crowd(x, y):
            return sum(1 for M in legions if M is not L and M["pos"] == [x, y])
        best = max(ex, key=lambda e: e[0] - 0.35 * crowd(e[1], e[2]) - (0.0 if [e[1], e[2]] != L["pos"] else -0.05))
        L["pos"] = [best[1], best[2]]
        L["status"] = f"Patrolling: on station at {territories[best[2]][best[1]]['name']}"
    else:
        L["status"] = "On station (nothing to protect yet)"

def depot_discount(L):
    x, y = L["pos"]
    s = settle_at(x, y)
    return 0.2 * s["level"] if s and s["type"] == "Supply Depot" else 0.0

def depot_heal_bonus(s):
    d = s["duty"]
    if d.startswith("grd:"):
        try:
            x, y = [int(v) for v in d[4:].split(",")]
        except Exception:
            return 1.0
        st = settle_at(x, y)
        if st and st["type"] == "Supply Depot":
            return 1.0 + 0.4 * st["level"]
    return 1.0

# ---- training grounds: slow, steady drilling of the reserve

_tg_t = [0.0]

def training_ground_tick(dt):
    n = blevels["Training Grounds"]
    if n <= 0 or training_cap <= 0:
        _tg_t[0] = 0.0
        return
    _tg_t[0] += dt
    if _tg_t[0] < max(15.0, 50.0 - 8.0 * n):
        return
    _tg_t[0] = 0.0
    cap = min(training_cap, 2 + n)
    drilled = 0
    for _ in range(n):
        best = None
        for kind in army:
            for r in range(cap):
                if ranks[kind][r] > 0 and (best is None or r < best[0]):
                    best = (r, kind)
                    break
        if best is None:
            break
        r, kind = best
        g, f = 3 * (r + 1), 1
        if resources["Gold"] < g or resources["Food"] < f:
            break
        resources["Gold"] -= g
        resources["Food"] -= f
        ranks[kind][r] -= 1
        ranks[kind][r + 1] += 1
        drilled += 1
    if drilled:
        sync_army()
        log_event(f"Training Grounds: {drilled} soldier{'s' if drilled > 1 else ''} drilled a rank higher.")

# ---- 0.5.5: raw-material market, so no material can ever lock the game

RAW_PRICES = {"Leather": 6, "Tin": 9, "Charcoal": 4, "Copper": 7, "Iron Ore": 6, "Wood": 3, "Stone": 3}

def missing_text(cost):
    out = []
    for k, v in cost.items():
        have = int(resources.get(k, 0))
        if have < v:
            out.append(f"{v - have} more {k}")
    return ", ".join(out) if out else "nothing"

def buy_raw(name, n=10):
    price = RAW_PRICES[name] * n
    if resources["Gold"] < price:
        notify(f"Need {price} gold for {n} {name}.")
        return
    resources["Gold"] -= price
    resources[name] += n
    notify(f"Bought {n} {name} for {price} gold.")
    play_sound("coin", 0.5)

# -------------------- BATTLE SIMULATION ---------------------

ORDERS = ["ADVANCE", "HOLD", "SHIELD WALL", "CHARGE", "FLANK", "RETREAT"]
ORDER_COLORS = {"ADVANCE": (230, 200, 110), "HOLD": (90, 150, 255),
                "SHIELD WALL": (90, 200, 120), "CHARGE": (235, 80, 70),
                "FLANK": (245, 220, 80), "RETREAT": (235, 235, 235)}
DEFAULT_KIT = {"armor": (1, 1), "helm": (0, 1), "shield": (0, 1), "weapon": (0, 1)}

class Soldier:
    def __init__(self, side, kind, x, y, hp_mult, dmg_mult, weight,
                 rank=1, kit=None, support=False, skill=None, disc=None):
        st = UNIT_STATS[kind]
        d = 1 if side == "player" else -1
        self.side = side
        self.kind = kind
        self.support = support
        self.rank = rank
        self.skill = int(clamp(skill if skill else RANKS[rank][1], 1, 10))
        self.disc = int(clamp(disc if disc else RANKS[rank][2], 1, 10))
        sk = self.skill
        self.p_guard = 0.96 if sk >= 2 else 1.0
        self.p_shove = (0.12 if sk >= 4 else 0.0) * (2.0 if sk >= 10 else 1.0)
        self.p_riposte = 0.0 if sk < 5 else (0.6 if sk >= 9 else 0.4)
        self.p_rip_dmg = 0.9 if sk >= 9 else 0.5
        self.p_feint = 0.05 if sk >= 6 else 0.0
        self.p_bind = 0.5 if sk >= 7 else 0.0
        self.p_flow = 0.05 if sk >= 8 else 0.0
        self.crit_bonus = 0.10 if sk >= 10 else 0.0
        self.hunt = None
        self.kit = kit or DEFAULT_KIT
        qa, qw = self.kit["armor"][1], self.kit["weapon"][1]
        self.dr = clamp(0.05 * (self.kit["armor"][0] - 1)
                        + (0.03 if qa == 2 else -0.03 if qa == 0 else 0.0), 0.0, 0.4)
        self.crit_resist = clamp(0.1 * self.kit["helm"][0], 0.0, 0.5)
        self.parry_bonus = 0.03 * self.kit["shield"][0]
        self.arrow_dr = 0.08 * self.kit["shield"][0]
        self.shielded = (kind in ("Infantry", "Spearmen") and not support and self.kit["shield"][0] > 0)
        self.moving = False
        self.cover = None
        self.cover_t = random.random() * 0.5
        wmult = 1.0 + 0.05 * self.kit["weapon"][0] + (0.05 if qw == 2 else -0.05 if qw == 0 else 0.0)
        self.home = (float(x), float(y))
        # Armies start off-screen and march into position.
        self.x = float(x) - d * 170.0
        self.y = float(y)
        self.weight = weight
        self.maxhp = st["hp"] * hp_mult * weight
        self.hp = self.maxhp
        self.dmg = st["dmg"] * dmg_mult * weight * (0.75 + 0.05 * self.skill) * wmult
        self.range = st["range"]
        self.speed = st["speed"]
        cd = st["cd"]
        if kind == "Archers":
            cd *= SKILL_RELOAD[self.skill - 1] * (0.92 if self.skill >= 8 else 1.0)
        else:
            cd *= 1.35 - 0.06 * self.skill
        if self.skill >= 10:
            cd *= 0.9
        self.cd = cd
        self.timer = random.uniform(0.0, cd)
        self.retarget = random.uniform(0.0, 0.5)
        self.target = None
        self.alive = True
        self.dead = False
        self.fled = False
        self.state = "fight"
        self.swing = 0.0
        self.swing_dir = (d, 0.0)
        self.hurt = 0.0
        self.face = d
        self.charge = (kind == "Cavalry")
        self.spear_t = 0.0
        self.jav = random.random() * 3.0
        self.pulled = False
        self.covered = False
        self.run = 0.0
        self.leader = False
        self.backup = False
        self.deputy = False
        self.att = 0
        self.aura = 1.0
        self.down = 0.0
        self.stun = 0.0
        self.reserve_until = 0.0
        self.flank = WORLD_H / 2.0 - FLANK_DY if y < WORLD_H / 2.0 else WORLD_H / 2.0 + FLANK_DY
        self.stam = 100.0
        self.kills = 0
        self.sq = None
        self.hold = None
        self.protect = rank >= 7 and not support
        self.gesture = 0.0
        self.mounted = False
        self.sids = []
        self.name = None
        self.look = None
        self.inj = 0.0

def place_block(n, x0, d, cy, spacing_y, max_per_col, spacing_x):
    pts = []
    for i in range(n):
        col = i // max_per_col
        idx = i % max_per_col
        in_col = min(max_per_col, n - col * max_per_col)
        pts.append((x0 - d * col * spacing_x,
                    cy + (idx - (in_col - 1) / 2.0) * spacing_y))
    return pts

def apply_doctrine(u):
    if not doctrine or u.support:
        return
    k = u.kind
    if has_doc("blunt"):
        u.p_bind = min(0.9, u.p_bind + 0.25)
    if has_doc("pole") and k == "Spearmen":
        u.range += 14
        u.dmg *= 1.10
    if has_doc("great") and k == "Infantry":
        u.dmg *= 1.12
        u.crit_bonus += 0.03
    if has_doc("chain"):
        u.dr = min(0.8, u.dr + 0.04)
    if has_doc("plate"):
        u.dr = min(0.8, u.dr + 0.05)
    if has_doc("angled"):
        u.arrow_dr = min(0.85, u.arrow_dr + 0.12)
    if has_doc("tower") and k in ("Infantry", "Spearmen"):
        u.p_guard *= 0.93
    if has_doc("parry"):
        u.parry_bonus += 0.06
    if has_doc("longbow") and k == "Archers":
        u.range *= 1.15
    if has_doc("rider") and k == "Cavalry":
        u.maxhp *= 1.10
        u.hp = u.maxhp
        u.dmg *= 1.10

def make_formation(side, roster, hp_m, dmg_m):
    # roster is sorted by rank (best first): veterans take the front ranks.
    d = 1 if side == "player" else -1
    front_x = 340.0 + FOX - START_PUSH if side == "player" else WORLD_W - 340.0 - FOX + START_PUSH
    mid = WORLD_H / 2.0
    by = {k: [r for r in roster if r["kind"] == k] for k in UNIT_ORDER}
    units = []

    def add(r, p):
        u = Soldier(side, r["kind"], p[0], p[1], hp_m[r["kind"]],
                    dmg_m[r["kind"]], r["weight"], r["rank"], r["kit"],
                    skill=r.get("skill"), disc=r.get("disc"))
        u.sids = r.get("sids", [])
        if side == "player":
            apply_doctrine(u)
        u.name = r.get("name") or gen_name()
        u.look = r.get("look") or make_look()
        u.inj = r.get("inj", 0.0)
        u.tint = r.get("tint")
        if u.inj > 0:
            f = u.inj / 100.0
            u.maxhp *= 1.0 - 0.4 * f
            u.hp = u.maxhp
            u.dmg *= 1.0 - 0.3 * f
            u.speed *= 1.0 - 0.25 * f
        units.append(u)
    n_sp, n_inf = len(by["Spearmen"]), len(by["Infantry"])
    pts = place_block(n_sp + n_inf, front_x, d, mid, 30, 18, 24)
    # Spearmen form the front rank, infantry stand right behind them and strike past their shoulders.
    pts.sort(key=lambda p: (abs(p[0] - front_x), abs(p[1] - mid)))
    sp_slots = pts[:n_sp]
    inf_slots = pts[n_sp:]
    for r, p in zip(by["Spearmen"], sp_slots):
        add(r, p)
    for r, p in zip(by["Infantry"], inf_slots):
        add(r, p)
    ax0 = front_x + d * 36 if (side == "player" and has_doc("frontarch")) else front_x - d * 80
    for r, p in zip(by["Archers"], place_block(len(by["Archers"]), ax0, d, mid, 34, 16, 26)):
        add(r, p)
    cav = by["Cavalry"]
    top = place_block((len(cav) + 1) // 2, front_x - d * 30, d, 70 + FOY, 26, 4, 24)
    bot = place_block(len(cav) // 2, front_x - d * 30, d, WORLD_H - 70 - FOY, 26, 4, 24)
    for i, r in enumerate(cav):
        add(r, top.pop(0) if (i % 2 == 0 and top) or not bot else bot.pop(0))
    return units

def make_cluster(side, hp_mult, mounted):
    d = 1 if side == "player" else -1
    bx = (340.0 + FOX - START_PUSH if side == "player" else WORLD_W - 340.0 - FOX + START_PUSH) - d * 170.0
    mid = WORLD_H / 2.0
    if side == "player" and has_doc("guard"):
        hp_mult *= 1.4
    cmd = Soldier(side, "Commander", bx, mid, hp_mult, 1.0, 1, 7, None, True)
    cmd.mounted = mounted
    bearer = Soldier(side, "Bearer", bx, mid - 20, 1.0, 1.0, 1, 4, None, True)
    musician = Soldier(side, "Musician", bx, mid + 20, 1.0, 1.0, 1, 3, None, True)
    return {"Commander": cmd, "Bearer": bearer, "Musician": musician}

def build_squads(units, side):
    squads = {}
    num = 0
    for kind in UNIT_ORDER:
        us = [u for u in units if u.side == side and u.kind == kind and not u.support]
        if not us:
            continue
        # Big groups are split into two numbered squads so the commander can give them different jobs.
        limit = 12 if kind == "Cavalry" else 16
        groups = [us]
        if len(us) >= limit:
            us.sort(key=lambda u: u.home[1])
            h = len(us) // 2
            groups = [us[:h], us[h:]]
        for gi, grp in enumerate(groups):
            num += 1
            sq = {"kind": kind, "side": side, "units": grp, "order": "ADVANCE",
                  "pending": None, "order_t": -99.0, "flash": 0.0, "shock": 0.0, "routed": False,
                  "start": len(grp), "disc": sum(u.disc for u in grp) / float(len(grp)),
                  "idx": gi + 1, "num": num}
            for u in grp:
                u.sq = sq
            ax = sum(u.home[0] for u in grp) / len(grp)
            ay = sum(u.home[1] for u in grp) / len(grp)
            sq.update({"form": kind != "Cavalry", "ax": ax, "ay": ay, "ax0": ax,
                       "speed": min(u.speed for u in grp)})
            for u in grp:
                u.off = (u.home[0] - ax, u.home[1] - ay)
            squads[kind if gi == 0 else kind + " 2"] = sq
    return squads

def enemy_kit(strength, kind):
    def q():
        return random.choice((0, 0, 1, 1, 1, 2)) if strength > 25 else random.choice((0, 0, 0, 1, 1, 1))
    return {"armor": (int(clamp(1 + strength // 9 + random.randint(-1, 1), 1, 6)), q()),
            "helm": (int(clamp(strength // 10 + random.randint(-1, 1), 0, 4)), q()),
            "shield": ((int(clamp(strength // 14 + random.randint(-1, 0), 0, 3)), q())
                       if kind in ("Infantry", "Spearmen") else (0, 1)),
            "weapon": (int(clamp(strength // 9 + random.randint(-1, 1), 0, 5)), q())}

def start_battle(tx, ty, relief=False, scn=None, headless=False):
    global battle, state, battle_paused, battle_speed, battle_acc, duck_timer, selected_strategy
    if not headless:
        init_audio()
    tile = territories[ty][tx]
    if scn:
        tile = {"strength": scn["enemy"]["strength"], "faction": scn["enemy"]["faction"],
                "name": scn.get("name", tile["name"]), "gold": 0, "food": 0}
    elif relief:
        tile = {"strength": tile["raid_strength"], "faction": tile["raid_faction"],
                "name": tile["name"], "gold": 0, "food": 0}
    style = FACTION_STYLE.get(tile.get("faction", "Kingdom"), FACTION_STYLE["Kingdom"])
    _hs = territories[ty][tx]
    if tile.get("faction", "Kingdom") == "Kingdom":
        style = kingdom_style_for(_hs.get("raid_house") if relief else (None if scn else _hs.get("house")), style)
    if scn:
        roster = entries_from([s for s in (by_id(i) for i in scn["ids"]) if s and s["inj"] < 70])
    elif PVP_OV and PVP_OV.get("player"):
        roster = [dict(r) for r in PVP_OV["player"]]
    else:
        roster = player_roster_entries()
    if not roster:
        if not headless:
            notify("Your soldiers are too wounded to fight.")
        return None
    army_l = {k: sum(r["weight"] for r in roster if r["kind"] == k) for k in UNIT_ORDER}
    ranks_l = {k: [0] * 9 for k in UNIT_ORDER}
    for r in roster:
        ranks_l[r["kind"]][r["rank"]] += r["weight"]
    n = sum(army_l.values())
    roster.sort(key=lambda r: -r["rank"])
    if not (PVP_OV and PVP_OV.get("spec")):
        assign_kits(roster)
    guard = 1.0 + min(0.15, 0.03 * (blevels["Watchtower"] + blevels["Walls"]
                                      + blevels["Gatehouse"]))
    hp_m = {k: guard for k in army}
    dmg_m = {k: 1.0 for k in army}
    # The commander alone picks the battle plan.
    T = scn["T"] if scn else player_tactics()
    tot_n = float(max(1, n))
    shares = {k: army_l[k] / tot_n for k in army}
    p_est = sum(army_l[k] * (1.0 + 0.12 * sum(r * c for r, c in enumerate(ranks_l[k])) / max(1, army_l[k]))
                for k in army)
    ratio = p_est / max(1.0, enemy_force_size(tile) * (1.0 + tile["strength"] / 120.0))
    strat = choose_strategy(T, shares, ratio)
    selected_strategy = strat
    p_thresh = 0.6 if strat == "RETREAT" else 0.2
    apply_strategy_mods(strat, T, hp_m, dmg_m)
    env = make_env(tile_terrain(tx, ty))
    field_kind = build_field(env, tx, ty, tile)
    pre = {"env": env, "tactic": {}, "style": {}, "surprise": {"player": 0.0, "enemy": 0.0}}
    pstyle = (scn.get("style") or SCN_STYLE.get(scn["kind"])) if scn else commander.get("style", "Counter-Puncher")
    setup_command(pre, "player", T, pstyle, shares, ratio, hp_m, dmg_m)
    sbonus = None
    if (scn or relief) and settle_at(tx, ty):
        # Defending your own settlement: its guards earn a tactical advantage.
        hpx, dmx, rgx = settle_battle_mods(tx, ty)
        for k in hp_m:
            hp_m[k] *= hpx
            dmg_m[k] *= dmx
        stl = territories[ty][tx]["settle"]
        sbonus = {"type": stl["type"], "level": stl["level"], "hp": hpx, "dmg": dmx, "rng": rgx}
    # Enemy army scales with the territory's strength (and so do its ranks and kit).
    st = tile["strength"]
    total = scn["count"] if scn and scn.get("count") else enemy_force_size(tile)
    mix = style["mix"]
    ec = {"Infantry": int(round(total * mix[0])), "Spearmen": int(round(total * mix[1])),
          "Archers": int(round(total * mix[2])),
          "Cavalry": int(round(total * mix[3])) if total >= 10 else 0}
    ec["Infantry"] = max(0, ec["Infantry"] + total - sum(ec.values()))
    e_roster = []
    foe_ov = [dict(r) for r in PVP_OV["foe"]] if (PVP_OV and PVP_OV.get("foe")) else None
    if foe_ov:
        e_roster = foe_ov
        e_roster.sort(key=lambda r: -r["rank"])
        ec = {k: sum(r["weight"] for r in e_roster if r["kind"] == k) for k in UNIT_ORDER}
        total = max(1, sum(ec.values()))
    for kind in ([] if foe_ov else UNIT_ORDER):
        for _ in range(ec[kind]):
            rk = int(clamp(round(random.gauss(st / 9.0 + style["rank"], 0.8)), 0, 7))
            lk = make_look()
            e_roster.append({"kind": kind, "rank": rk, "weight": 1,
                             "kit": enemy_kit(max(0, st + style["kit"]), kind),
                             "name": gen_name(lk["sex"]), "look": lk})
    e_roster.sort(key=lambda r: -r["rank"])
    e_hp = (1.0 + st / 250.0) * style["hp"]
    e_dmg = (1.0 + st / 400.0) * style["dmg"]
    if not foe_ov:
        age = 1.0 + min(0.4, 0.025 * (year - 1))   # hostile lands harden as the years go by
        e_hp *= age
        e_dmg *= age
    if foe_ov:
        e_hp = e_dmg = guard                       # a human army: gear and rank do the work
    e_hp_d = {k: e_hp for k in ec}
    e_dmg_d = {k: e_dmg for k in ec}
    e_T = max(1, enemy_tactics(st) - style["tac"])
    etot = float(max(1, sum(ec.values())))
    e_share = {k: ec[k] / etot for k in ec}
    setup_command(pre, "enemy", e_T, pick_style(tile.get("faction", "Kingdom")), e_share,
                  1.0 / max(0.05, ratio), e_hp_d, e_dmg_d)
    units = make_formation("player", roster, hp_m, dmg_m)
    units += make_formation("enemy", e_roster, e_hp_d, e_dmg_d)
    if strat == "RESERVE":
        inf = [u for u in units if u.side == "player" and u.kind == "Infantry"]
        for u in inf[:max(1, int(len(inf) * 0.3))]:
            u.reserve_until = 14.0
    cmd_hp = 1.0 + 0.1 * ((T if scn else commander["level"]) - 1)
    clusters = {"player": make_cluster("player", cmd_hp, army_l["Cavalry"] > 0),
                "enemy": make_cluster("enemy", 0.8 + st / 60.0, total >= 14)}
    for side in ("player", "enemy"):
        units += list(clusters[side].values())
    for i_u, u_u in enumerate(units):
        u_u.uid = i_u
    squads = {"player": build_squads(units, "player"), "enemy": build_squads(units, "enemy")}
    b = {
        "t": 0.0, "units": units, "arrows": [], "effects": [], "corpses": [],
        "signals": [], "banners": [], "sfx": [], "volley": 0, "volley_t": 0.0,
        "squads": squads, "cmd": clusters,
        "fallen": {"player": False, "enemy": False},
        "repl": {"player": 0.0, "enemy": 0.0},
        "repl_done": {"player": False, "enemy": False},
        "target": (tx, ty), "name": tile["name"], "strategy": strat,
        "tac": {"player": T, "enemy": max(1, enemy_tactics(st) - style["tac"])},
        "relief": relief, "faction": tile.get("faction", "Kingdom"), "loot": style["loot"],
        "think": {"player": 0.0, "enemy": 0.0}, "log": [], "withdraw": False,
        "start": {"player": dict(army_l), "enemy": dict(ec)},
        "dead": {"player": {k: 0 for k in army}, "enemy": {k: 0 for k in army}},
        "dead_r": {"player": {}, "enemy": {}},
        "dead_units": {"player": 0, "enemy": 0},
        "n_units": {"player": max(1, sum(1 for u in units if u.side == "player" and not u.support)),
                    "enemy": max(1, sum(1 for u in units if u.side == "enemy" and not u.support))},
        "marks": {"prints": [], "blood": [], "drops": []}, "print_t": 0.0, "print_c": 0,
        "civs": make_civilians(), "support": support_level(),
        "p_thresh": p_thresh, "first_blood": False, "over": False,
        "end_timer": 0.0, "outcome": None, "result": None,
        "scn": scn, "headless": headless, "fx": [], "env": env,
        "tactic": pre["tactic"], "style": pre["style"], "surprise": pre["surprise"],
        "grid": env["grid"], "field": field_kind,
        "settle": sbonus, "rng_p": sbonus["rng"] if sbonus else 1.0,
        "hpm_p": hp_m, "dmgm_p": dmg_m
    }
    if pstyle == "Opportunist":
        b["loot"] = b["loot"] * 1.25
    if PVP_OV is not None:
        b["pvp_pl"] = roster
        b["no_backup"] = True
    post_deploy(b)
    setup_weather(b)
    layout_battle(b)
    convoy_escort_layout(b)
    assign_leaders(b)
    apply_field_cap(b)
    spawn_role_units(b)
    if headless:
        return b
    park_current()
    battle = b
    battle_paused = False
    battle_speed = 1
    battle_acc = 0.0
    duck_timer = 0.0
    reset_camera()
    state = "BATTLE"
    notify("Battle for " + tile["name"] + " begins! " + (scn.get("cmd_name", "The captain") if scn else commander["name"])
           + " plans: " + (b["tactic"].get("player") or strat) + ".", 5.0)
    b["log"].append((0.0, "Plan: " + tactic_line(b)))

def mark_caps():
    return {"LOW": (160, 240, 120), "MEDIUM": (220, 380, 190)}.get(settings["graphics"], (300, 520, 260))

def add_blood(b, u, size, chance):
    if random.random() > chance:
        return
    m = b["marks"]["blood"]
    m.append([u.x + random.uniform(-4, 4), u.y + random.uniform(-4, 4), size, b["t"]])
    cap = mark_caps()[1]
    if len(m) > cap:
        del m[:40]

def add_drop(b, u):
    if u.support:
        return
    m = b["marks"]["drops"]
    shield = u.kit["shield"][0] > 0 and u.kind in ("Infantry", "Spearmen")
    m.append([u.x + random.uniform(-6, 6), u.y + random.uniform(-6, 6), u.kind,
              random.uniform(0, 3.14), shield, u.side, b["t"]])
    cap = mark_caps()[2]
    if len(m) > cap:
        del m[:20]

def add_prints(b, dt):
    if settings["graphics"] == "LOW":
        return
    b["print_t"] += dt
    if b["print_t"] < 0.5:
        return
    b["print_t"] = 0.0
    b["print_c"] = (b["print_c"] + 1) % 3
    m = b["marks"]["prints"]
    c = b["print_c"]
    for i, u in enumerate(b["units"]):
        if i % 3 == c and u.alive and not u.support and u.state != "rout":
            m.append([u.x, u.y, u.face, b["t"]])
    cap = mark_caps()[0]
    if len(m) > cap:
        del m[:len(m) - cap]

def make_civilians():
    n = int(clamp((civilians() + 1) // 2, 0, 14))
    civs = []
    for i in range(n):
        civs.append({"x": random.uniform(60 + FOX, 190 + FOX), "y": random.uniform(130, WORLD_H - 130),
                     "ph": random.uniform(0, 6.28), "role": random.choice(["water", "litter", "ammo"])})
    return civs

def move_to(u, tx, ty, speed, dt):
    dx, dy = tx - u.x, ty - u.y
    dist = math.hypot(dx, dy)
    if dist < 0.5:
        return
    step = min(dist, speed * dt)
    u.x += dx / dist * step
    u.y += dy / dist * step
    if abs(dx) > 0.5:
        u.face = 1 if dx > 0 else -1

def pick_target(u, foes):
    # Spread the attackers: a target already swarmed by three men is passed over for the next nearest.
    h = u.hunt
    if h is not None and h.alive and (h.x - u.x) ** 2 + (h.y - u.y) ** 2 < 260.0 ** 2 \
            and (h.att < 3 or u.kind == "Cavalry" or u.kind == "Archers"):
        return h
    best, bd = None, 1e18
    uk = u.kind
    for f in foes:
        d2 = (f.x - u.x) ** 2 + (f.y - u.y) ** 2
        if uk != "Archers":
            d2 *= 1.0 + 0.7 * f.att
        fk = f.kind
        if uk == "Cavalry" and fk == "Archers":
            d2 *= 0.35     # cavalry hunt archers first
        elif uk == "Cavalry" and fk == "Spearmen":
            d2 *= 2.4      # ...and avoid riding onto pikes
        elif uk == "Spearmen" and fk == "Cavalry":
            d2 *= 0.5      # pikes turn on the horse
        elif uk == "Archers" and f.shielded and fk != "Archers":
            d2 *= 1.8      # arrows are wasted on shields
        elif uk == "Infantry" and fk == "Archers":
            d2 *= 0.7      # a bowman close by is a quick kill
        if f.hp < 0.35 * f.maxhp:
            d2 *= 0.6      # finish the wounded
        if d2 < bd:
            best, bd = f, d2
    return best

def squad_center(sq):
    us = [u for u in sq["units"] if u.alive and u.state != "rout"]
    if not us:
        return None, None
    return sum(u.x for u in us) / len(us), sum(u.y for u in us) / len(us)

def banner_of(b, side):
    for bn in b["banners"]:
        if bn["side"] == side:
            return bn
    return None

def commander_fall(b, u):
    global duck_timer
    side = u.side
    b["fallen"][side] = True
    b["repl"][side] = 14.0
    b["banners"].append({"x": u.x, "y": u.y, "side": side})
    for sq in b["squads"][side].values():
        cx, cy = squad_center(sq)
        if cx is not None and math.hypot(cx - u.x, cy - u.y) < 360:
            sq["shock"] = 2.0
    if side == "player":
        play_sound("heartbeat", 0.9)
        play_sound("ring", 0.5)
        duck_timer = 2.0
        if not b.get("headless"):
            notify("Your commander has fallen! The banner drops.", 4.0)
    else:
        notify("The enemy commander has fallen!", 4.0)

def kill(u, b, killer=None):
    u.alive = False
    u.dead = True
    if killer is not None:
        killer.kills += 1
    b["corpses"].append([u.x, u.y, u.side, u.kind, fade_for("corpse_fade")])
    fx_fall(b, u)
    if not mute_sim and settings["graphics"] != "LOW":
        spawn_fx(b, u.x, u.y + 2, "dust", 4)
    add_blood(b, u, 6.0, 1.0)
    add_drop(b, u)
    if len(b["sfx"]) < 40 and random.random() < 0.35:
        b["sfx"].append("grunt")
    if u.support:
        if u.kind == "Commander" and not getattr(u, "deputy", False):
            commander_fall(b, u)
        return
    if u.leader:
        leader_fall(b, u)
    b["dead"][u.side][u.kind] += u.weight
    b["dead_units"][u.side] += 1
    key = (u.kind, u.rank)
    b["dead_r"][u.side][key] = b["dead_r"][u.side].get(key, 0) + u.weight

def surface_for(target, parried):
    if target.kit["shield"][0] > 0 and (parried or random.random() < 0.35):
        return "wood"
    a = target.kit["armor"]
    if a[0] >= 6 or (a[0] >= 5 and a[1] == 2):
        return "plate"
    if a[0] >= 3:
        return "mail"
    return "flesh"

F = {"block": True, "smart": True, "form": True, "cover": True, "wd": True}

def arrow_block(u, a):
    if not F["block"]:
        return 0.0
    # Shields stop most arrows while the bearer stands still; on the move they stop few.
    # Soldiers sheltering right behind a stationary shield-bearer are covered too.
    if u.shielded:
        base = 0.55 + 0.07 * u.kit["shield"][0]
        if u.moving:
            base *= 0.4
        else:
            base += 0.2
        if u.sq and u.sq["order"] == "SHIELD WALL":
            base += 0.08
        if (a.x - u.x) * u.face < -25:
            base *= 0.2                                   # shot in the back
        return min(0.93, base)
    c = u.cover
    if c is not None and c.alive and not c.moving and abs(c.x - u.x) < 40 and abs(c.y - u.y) < 32 \
            and (c.x - u.x) * (1 if u.side == "player" else -1) > 0:
        return 0.55
    return 0.0

def hit(target, dmg, attacker, b, ranged=False, charge=False):
    if mods["god"] and target.side == "player":
        return
    if ranged and not target.support:
        blk = arrow_block(target, attacker)
        if blk > 0 and random.random() < blk:
            b["blocked"] = b.get("blocked", 0) + 1
            if not mute_sim and settings["graphics"] != "LOW" and random.random() < 0.4:
                spawn_fx(b, target.x, target.y - 4, "spark", 1)
            if random.random() < 0.5:
                fx_block(b, target, attacker)
            return
    mult = 1.0
    if attacker.kind == "Spearmen" and target.kind == "Cavalry":
        mult = 1.8
    if charge:
        mult *= 1.6 * wx_charge(b)
    # Armor-gap crit (Skill), reduced by the target's helmet.
    crit = random.random() < (SKILL_CRIT[attacker.skill - 1] + attacker.crit_bonus) * (1.0 - target.crit_resist)
    if crit:
        mult *= 1.8
    parried = False
    if not ranged and random.random() < SKILL_PARRY[target.skill - 1] + target.parry_bonus + target.p_flow:
        mult *= 0.3
        parried = True
        fx_parry(b, target, attacker)
        if target.p_riposte and attacker.alive and not attacker.support \
                and random.random() < target.p_riposte:           # Riposte / Masterstroke
            attacker.hp -= target.dmg * target.p_rip_dmg * random.uniform(0.8, 1.2) * (1.0 - attacker.dr)
            if attacker.hp <= 0:
                kill(attacker, b, target)
    mult *= (1.0 - target.dr * (1.0 - attacker.p_bind))
    tc = b["grid"].get((int(target.x) // CELL, int(target.y) // CELL))
    if tc is not None and tc[2] > 0.0:
        mult *= 1.0 - tc[2] * (1.0 if ranged else 0.5)         # cover from houses, walls, towers, trees
    if not ranged:
        mult *= target.p_guard
    if b["t"] < b["surprise"][attacker.side]:
        mult *= 1.25
    if ranged:
        mult *= (1.0 - target.arrow_dr)
    if target.sq and target.sq["order"] == "SHIELD WALL" and target.kind in ("Infantry", "Spearmen"):
        mult *= 0.55 if (target.side == "player" and has_doc("lock")) else 0.65
    target.hp -= dmg * mult * random.uniform(0.8, 1.2)
    target.hurt = 0.15
    if not ranged and attacker.p_shove and random.random() < attacker.p_shove:
        target.timer += 0.5 if attacker.skill < 10 else 0.9      # shove / stagger
    add_blood(b, target, 2.0 + min(3.0, dmg * mult / 6.0), 0.5)
    b["effects"].append([target.x, target.y, 0.0, 1 if crit else 0])
    if not ranged and not parried:
        fx_slash(b, target, attacker, crit)
    if not mute_sim and settings["graphics"] != "LOW":
        spawn_fx(b, target.x, target.y - 4, "spark", 2 if crit else 1)
    b["first_blood"] = True
    if len(b["sfx"]) < 40:
        weapon = "arrow" if ranged else ("spear" if attacker.kind == "Spearmen" else "blade")
        b["sfx"].append(weapon + "_" + surface_for(target, parried))
    if target.hp <= 0 and target.alive:
        kill(target, b, attacker)

def shoot(u, tg, b):
    sc = SKILL_SCATTER[u.skill - 1] * (0.85 if u.skill >= 6 else 1.0)
    ex = tg.x + random.uniform(-sc, sc)
    ey = tg.y + random.uniform(-sc, sc)
    dx, dy = ex - u.x, ey - u.y
    dist = math.hypot(dx, dy) or 1.0
    b["arrows"].append({"x": u.x, "y": u.y, "vx": dx / dist, "vy": dy / dist,
                        "left": dist, "dmg": u.dmg * (0.6 + 0.4 * u.stam / 100.0),
                        "side": u.side, "src": u})
    b["volley"] += 1
    if len(b["sfx"]) < 40 and random.random() < 0.25:
        b["sfx"].append("whoosh")
    u.swing = 0.15
    u.swing_dir = (dx / dist, dy / dist)

def update_arrows(b, dt, active):
    for a in b["arrows"][:]:
        step = ARROW_SPEED * dt
        a["x"] += a["vx"] * step
        a["y"] += a["vy"] * step
        a["left"] -= step
        if a["left"] <= 0:
            foes = active["enemy" if a["side"] == "player" else "player"]
            best, bd = None, 144.0
            for f in foes:
                if not f.alive:
                    continue
                d2 = (f.x - a["x"]) ** 2 + (f.y - a["y"]) ** 2
                if d2 < bd:
                    best, bd = f, d2
            if best:
                hit(best, a["dmg"], a["src"], b, ranged=True)
            b["arrows"].remove(a)

# -------------------- ORDERS (VISIBLE COMMANDER) ------------

def order_delay(b, sq):
    # Discipline sets how long a squad takes to react after the signal.
    disc = sq["disc"]
    lo = int(clamp(math.floor(disc) - 1, 0, 9))
    hi = min(9, lo + 1)
    frac = disc - math.floor(disc)
    delay = DISC_DELAY[lo] * (1.0 - frac) + DISC_DELAY[hi] * frac
    side = sq["side"]
    if b["fallen"][side] and not b["repl_done"][side]:
        delay += 3.0                       # no commander: wait for an officer
    else:
        cmd = b["cmd"][side]["Commander"]
        cx, cy = squad_center(sq)
        if cmd.alive and cx is not None and math.hypot(cmd.x - cx, cmd.y - cy) > 450:
            delay += 2.0                   # out of the commander's sight
    if side == "player" and doctrine:
        if has_doc("drill"):
            delay *= 0.85
        if has_doc("horns"):
            delay *= 0.7
    return delay

def update_orders(b, dt):
    for side in ("player", "enemy"):
        if b["fallen"][side] and not b["repl_done"][side]:
            b["repl"][side] -= dt
            if b["repl"][side] <= 0:
                b["repl_done"][side] = True
                if side == "player":
                    notify("A replacement officer steps forward.", 3.0)
        for sq in b["squads"][side].values():
            sq["flash"] = max(0.0, sq["flash"] - dt)
            sq["shock"] = max(0.0, sq["shock"] - dt)
            p = sq["pending"]
            if p:
                p["left"] -= dt
                if p["left"] <= 0:
                    sq["order"] = p["order"]
                    sq["order_t"] = b["t"]
                    sq["pending"] = None
                    sq["flash"] = 0.9
                    if sq["order"] in ("HOLD", "SHIELD WALL"):
                        form_hold(b, sq)
                    else:
                        for u in sq["units"]:
                            u.hold = (u.x, u.y)
                    play_sound("flap", 0.5)
    for s in b["signals"][:]:
        if b["t"] > s["t0"] + s["dur"] + 0.8:
            b["signals"].remove(s)

def update_formations(b, dt):
    # Squads keep their shape: an anchor marches toward the enemy and soldiers hold
    # their slots around it until a foe is close. Low discipline breaks ranks sooner.
    t = b["t"]
    if t < DEPLOY_TIME:
        return
    for side in ("player", "enemy"):
        foe_side = "enemy" if side == "player" else "player"
        foes = [u for u in b["units"] if u.side == foe_side and u.alive
                and u.state != "rout" and not u.support]
        if not foes:
            continue
        d = 1 if side == "player" else -1
        for sq in b["squads"][side].values():
            if not sq["form"] or sq["routed"]:
                continue
            alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
            if not alive:
                continue
            order = sq["order"]
            if order not in ("ADVANCE", "CHARGE", "FLANK"):
                continue
            ax, ay = sq["ax"], sq["ay"]
            lag = sum(math.hypot(u.x - (ax + u.off[0]), u.y - (ay + u.off[1]))
                      for u in alive) / len(alive)
            bd, best = 9e18, None
            for f in foes:
                dd = (f.x - ax) ** 2 + (f.y - ay) ** 2
                if dd < bd:
                    bd, best = dd, f
            dist = math.sqrt(bd)
            stop = 70.0 if sq["kind"] != "Archers" else UNIT_STATS["Archers"]["range"] * 0.8
            v = sq["speed"] * (1.25 if order == "CHARGE" else 0.85)
            if lag > 35:
                v *= 0.3
            if sq["kind"] == "Spearmen" and t < SPEAR_HOLD and order == "ADVANCE" and dist > 110:
                gx = sq["ax0"] + d * 55
                if (gx - ax) * d > 0:
                    sq["ax"] = ax + d * min(abs(gx - ax), v * 0.7 * dt)
                continue
            if dist > stop:
                vx, vy = (best.x - ax) / dist, 0.6 * (best.y - ay) / dist
                n = math.hypot(vx, vy) or 1.0
                sq["ax"] = clamp(ax + vx / n * v * dt, 10, WORLD_W - 10)
                sq["ay"] = clamp(ay + vy / n * v * dt, 10, WORLD_H - 10)

def check_squad_breaks(b):
    for side in ("player", "enemy"):
        for sq in b["squads"][side].values():
            if sq["routed"] or sq["start"] < 2:
                continue
            alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
            dead_frac = 1.0 - len(alive) / float(sq["start"])
            idx = int(clamp(round(sq["disc"]) - 1, 0, 9))
            thr = DISC_BREAK[idx]
            if thr is None or not alive:
                continue
            if b["fallen"][side] and not b["repl_done"][side]:
                thr *= 0.8
            if sq.get("leader") is not None:
                thr = min(1.0, thr * 1.12)      # a living leader steadies the squad
            top = max(u.rank for u in alive)
            if top >= 8:
                thr = min(1.0, thr * 1.3)      # a champion stops the rout
            elif top >= 7:
                thr = min(1.0, thr * 1.15)     # knights anchor morale
            if dead_frac >= thr:
                sq["routed"] = True
                for u in alive:
                    u.state = "rout"
                if side == "player":
                    notify(f"Your {sq['kind']} break and flee!", 3.5)

# -------------------- SOLDIER AI ----------------------------

def update_support(u, b, dt, foes, t):
    d = 1 if u.side == "player" else -1
    u.gesture = max(0.0, u.gesture - dt)
    cc = b.get("_ctr")
    if cc is None or cc[0] != b["t"]:
        cc = (b["t"], {})
        b["_ctr"] = cc
    ctr = cc[1].get(u.side)
    if ctr is None:
        own = [v for v in b["units"] if v.alive and v.side == u.side
               and not v.support and v.state != "rout"]
        ctr = (sum(v.x for v in own) / len(own), sum(v.y for v in own) / len(own)) if own else False
        cc[1][u.side] = ctr
    if ctr:
        fx, fy = ctr
    else:
        fx, fy = u.x, u.y
    near, nd = None, 1e18
    for f in foes:
        d2 = (f.x - u.x) ** 2 + (f.y - u.y) ** 2
        if d2 < nd:
            near, nd = f, d2
    if u.kind == "Commander":
        if near is not None and nd < 70 * 70:
            dist = math.sqrt(nd) or 1.0
            if dist <= u.range + 5:
                u.timer -= dt
                if u.timer <= 0:
                    u.timer = u.cd
                    u.swing = 0.2
                    u.swing_dir = ((near.x - u.x) / dist, (near.y - u.y) / dist)
                    hit(near, u.dmg, u, b)
            move_to(u, u.x - (near.x - u.x) / dist * 40, u.y - (near.y - u.y) / dist * 40,
                    u.speed * 1.2, dt)
        else:
            move_to(u, fx - d * 150, clamp(fy, 90, WORLD_H - 90), u.speed * 0.6, dt)
    else:
        lead = b["cmd"][u.side]["Commander"]
        if lead.alive:
            off = -22 if u.kind == "Bearer" else 22
            move_to(u, lead.x - d * 6, lead.y + off, u.speed, dt)
        else:
            move_to(u, u.x - d * 60, u.y, u.speed, dt)
    u.swing = max(0.0, u.swing - dt)
    u.hurt = max(0.0, u.hurt - dt)

def find_cover(b, u, d):
    # The nearest shield-bearer standing a little ahead of this unit.
    if b.get("sh_t", -9.0) < b["t"] - 0.4:
        b["sh_t"] = b["t"]
        b["sh"] = {"player": [], "enemy": []}
        for v in b["units"]:
            if v.alive and v.shielded and v.state != "rout":
                b["sh"][v.side].append(v)
        cn = {}
        for v in b["units"]:
            c0 = v.cover
            if c0 is not None and v.alive and c0.alive:
                cn[id(c0)] = cn.get(id(c0), 0) + 1
        b["cov_n"] = cn
    best, bd = None, 95.0 * 95.0
    for v in b["sh"][u.side]:
        fx = (v.x - u.x) * d
        if fx < 4 or fx > 80:
            continue
        if b["cov_n"].get(id(v), 0) >= 2 and v is not u.cover:
            continue                                  # a shield only shelters two
        dd = fx * fx + (v.y - u.y) ** 2 * 0.6
        if v.moving:
            dd *= 1.6
        if dd < bd:
            best, bd = v, dd
    return best

def hold_position(u, b, d, spd, dt):
    # Holding troops without shields tuck in behind the nearest shield-bearer; the rest keep their slot.
    if not u.shielded and u.kind != "Cavalry" and F["cover"]:
        u.cover_t -= dt
        if u.cover_t <= 0:
            u.cover_t = 0.5 + random.random() * 0.3
            u.cover = find_cover(b, u, d)
        c = u.cover
        if c is not None and c.alive and c.state != "rout":
            sx = c.x - d * 15.0
            sy = c.y + ((int(u.home[1]) % 5) - 2) * 5.0
            if math.hypot(sx - u.x, sy - u.y) > 4:
                move_to(u, sx, sy, spd * 0.7, dt)
            return
        u.cover = None
    if u.hold is None:
        u.hold = (u.x, u.y)
    if math.hypot(u.x - u.hold[0], u.y - u.hold[1]) > 6:
        move_to(u, u.hold[0], u.hold[1], spd * 0.6, dt)

def form_hold(b, sq):
    # A squad told to HOLD forms up: shield-bearers in a front line (tight for SHIELD WALL),
    # spears and others in ranks behind them, archers stand behind the line, horsemen guard the ends.
    side = sq["side"]
    d = 1 if side == "player" else -1
    us = [u for u in sq["units"] if u.alive and u.state != "rout"]
    if not us:
        return
    if not F["form"]:
        for u in us:
            u.hold = (u.x, u.y)
        return
    n = len(us)
    cx = sum(u.x for u in us) / n
    cy = sum(u.y for u in us) / n
    kind = sq["kind"]
    if kind in ("Infantry", "Spearmen"):
        tight = 13.0 if sq["order"] == "SHIELD WALL" else 19.0
        us.sort(key=lambda u: (-u.kit["shield"][0], u.home[1]))
        per = max(4, int(520 // tight))              # wide lines, many ranks: no clumps
        rows = (n + per - 1) // per
        per = (n + rows - 1) // rows
        for i, u in enumerate(us):
            r, c = divmod(i, per)
            u.hold = (clamp(cx - d * r * tight * 0.95, 20, WORLD_W - 20),
                      clamp(cy + (c - (per - 1) / 2.0) * tight, 30, WORLD_H - 30))
        return
    front = [u for u in b["units"] if u.side == side and u.alive and u.state != "rout"
             and not u.support and u.kind in ("Infantry", "Spearmen")]
    if not front:
        for u in us:
            u.hold = (u.x, u.y)
        return
    lx = sum(u.x for u in front) / len(front)
    y0 = min(u.y for u in front)
    y1 = max(u.y for u in front)
    us.sort(key=lambda u: u.home[1])
    if kind == "Archers":
        span = max(y1 - y0, 15.0 * 12)
        yc = (y0 + y1) / 2.0
        for i, u in enumerate(us):
            row, col = divmod(i, 12)
            m = min(12, n - row * 12)
            u.hold = (clamp(lx - d * (34 + row * 16), 20, WORLD_W - 20),
                      clamp(yc + ((col + 0.5) / m - 0.5) * span, 30, WORLD_H - 30))
    else:
        for i, u in enumerate(us):
            u.hold = (clamp(lx - d * (30 + (i // 2) * 14), 20, WORLD_W - 20),
                      clamp((y0 - 35) if i % 2 == 0 else (y1 + 35), 30, WORLD_H - 30))

def soldier_ai(u, b, dt, foes, t):
    d = 1 if u.side == "player" else -1
    sq = u.sq
    order = sq["order"] if sq else "ADVANCE"
    cut = DISC_STAMINA[u.disc - 1]
    tired = 0.6 + 0.4 * (u.stam / 100.0)
    spd = u.speed * tired * (1.3 if order == "CHARGE" else 1.0)
    cl = b["grid"].get((int(u.x) // CELL, int(u.y) // CELL))
    rb = 1.0
    if cl is not None:
        spd *= cl[1] if u.kind == "Cavalry" else cl[0]
        rb = cl[3]
    spd *= wx_speed(b, u)
    rb *= wx_range(b)
    if u.side == "player":
        rb *= b.get("rng_p", 1.0)
    if u.reserve_until > t:
        move_to(u, u.home[0], u.home[1], spd, dt)
        return
    u.timer -= dt
    u.retarget -= dt
    if order == "RETREAT":
        _w = u.sq.get("wpt") if (u.sq is not None and u.sq.get("cmd")) else None
        if _w:
            move_to(u, _w[0] + u.off[0] * 0.6, _w[1] + u.off[1] * 0.6, spd * 0.9, dt)
        else:
            move_to(u, 30 if u.side == "player" else WORLD_W - 30, u.y, spd * 0.9, dt)
        return
    if u.target is None or not u.target.alive or u.target.state == "rout" \
            or u.retarget <= 0:
        if u.target is not None and u.target.att > 0:
            u.target.att -= 1
        u.target = pick_target(u, foes)
        if u.target is not None:
            u.target.att += 1
        u.retarget = 0.5 + random.random() * 0.4
    tg = u.target
    if tg is None:
        return
    cp = b.get("convoy_pos")
    if cp and u.side == "player" and not u.backup:
        # Escorts never wander from the wagons: foes beyond the leash are ignored, and strays come back.
        leash = (150.0 if u.kind != "Cavalry" else 210.0) + max(0.0, t - 60.0) * 6.0   # a lingering foe is eventually hunted down
        if math.hypot(tg.x - cp[0], tg.y - cp[1]) > leash or math.hypot(u.x - cp[0], u.y - cp[1]) > leash + 40:
            if math.hypot(u.x - u.home[0], u.y - u.home[1]) > 6:
                move_to(u, u.home[0], u.home[1], spd, dt)
            u.face = 1 if tg.x > u.x else -1
            if u.kind == "Archers" and u.timer <= 0 and math.hypot(tg.x - u.x, tg.y - u.y) <= u.range * rb:
                shoot(u, tg, b)
                u.timer = u.cd
            return
    if u.protect and b["fallen"][u.side]:
        bn = banner_of(b, u.side)
        if bn and math.hypot(tg.x - bn["x"], tg.y - bn["y"]) > 170:
            move_to(u, bn["x"], bn["y"], spd, dt)      # knights guard the banner
            return
    dx, dy = tg.x - u.x, tg.y - u.y
    dist = math.hypot(dx, dy) or 0.01
    held = order in ("HOLD", "SHIELD WALL")
    if u.side == "enemy" and order == "ADVANCE" and dist > 110:
        spd *= 0.5 if u.kind == "Cavalry" else 0.62          # the enemy marches at a walk until the lines are close
    if u.kind == "Cavalry":
        if held and dist < 170:
            held = False                    # horse never sit still with a foe this close
        if u.hp < 0.28 * u.maxhp and dist < 110 and order != "CHARGE":
            u.flee_t = 2.5
        if getattr(u, "flee_t", 0.0) > 0:
            u.flee_t -= dt
            move_to(u, u.x - d * 60, u.y + (40 if u.y < WORLD_H / 2 else -40), spd * 1.1, dt)
            return
    if sq and sq["form"] and not sq["routed"] and not held:
        free = 60.0 + (10 - u.disc) * 8.0
        if u.kind == "Archers":
            free = u.range
        if dist > free:
            sx, sy = sq["ax"] + u.off[0], sq["ay"] + u.off[1]
            off = math.hypot(sx - u.x, sy - u.y)
            if off > 3:
                move_to(u, sx, sy, spd * (1.15 if off > 25 else 0.9), dt)
            u.face = 1 if (sx - u.x if off > 3 else d) >= 0 else -1
            return
    if u.kind == "Archers":
        if dist <= u.range * rb and u.timer <= 0:
            shoot(u, tg, b)
            u.timer = u.cd
            u.stam -= 1.0 * (1 - cut)
        if held:
            hold_position(u, b, d, spd, dt)
        elif order != "CHARGE" and u.side == "player" and doctrine and has_doc("frontarch") and dist < 140:
            move_to(u, u.x - d * 60, u.y, spd * 0.95, dt)          # front archers fall back behind the line
        elif order != "CHARGE" and dist < 90:
            move_to(u, u.x - dx / dist * 40, u.y - dy / dist * 40, spd * 0.9, dt)
        elif dist > u.range * 0.95:
            move_to(u, tg.x, tg.y, spd, dt)
        u.face = 1 if dx > 0 else -1
        return
    reach = u.range + 5
    if u.side == "player" and doctrine and u.kind in ("Infantry", "Spearmen") and has_doc("throw"):
        u.jav -= dt
        if u.jav <= 0 and reach + 6 < dist < 110 and dist > 0:
            u.jav = 4.0 + random.random()
            hit(tg, u.dmg * 0.8, u, b, True)
            fx_javelin(b, u, tg)
    covered = False
    if u.kind == "Infantry":
        if u.spear_t <= t:
            u.spear_t = t + 0.4 + random.random() * 0.2
            sp = spear_list(b, u.side)
            d2 = 1 if u.side == "player" else -1
            u.covered = False
            for s in sp:
                fx = (s.x - u.x) * d2
                if 6 < fx < 34 and abs(s.y - u.y) < 17:
                    u.covered = True
                    break
        covered = u.covered
        if covered:
            reach += 22                       # a spear-wall in front: strike past its shoulder
    if dist <= reach:
        u.face = 1 if dx > 0 else -1
        if u.timer <= 0:
            u.timer = u.cd
            u.swing = 0.2
            u.swing_dir = (dx / dist, dy / dist)
            u.stam -= 2.5 * (1 - cut) * (1.25 - 0.03 * u.skill)
            ramming = u.kind == "Cavalry" and (u.charge or u.run >= 70.0)
            if random.random() < clamp(0.80 + 0.05 * (u.skill - tg.skill)
                                        + (u.p_feint if u.skill > tg.skill else 0.0), 0.3, 0.97) or ramming:
                hit(tg, u.dmg * (0.6 + 0.4 * u.stam / 100.0) * (1.12 if (covered and u.side == "player" and has_doc("combined")) else 1.0), u, b, False, ramming or u.charge)
            if ramming and u.alive:
                ram_impact(u, tg, b, foes)
            u.charge = False
            u.run = 0.0
        return
    if covered and dist < reach + 70 and u.sq and u.sq["order"] != "CHARGE":
        u.face = 1 if dx > 0 else -1      # wait behind the spears rather than push past them
        return
    if held:
        hold_position(u, b, d, spd, dt)
        if dist < 260:
            u.face = 1 if dx > 0 else -1
        return
    if u.kind == "Spearmen" and t < SPEAR_HOLD and order == "ADVANCE" and dist > 110:
        # Spearmen hold a defensive line until the enemy is close.
        move_to(u, u.home[0] + d * 55, u.home[1], spd * 0.7, dt)
        return
    vx, vy = dx / dist, dy / dist
    wide = (u.kind == "Cavalry" and dist > 240) or (order == "FLANK" and dist > 150)
    if wide and abs(u.flank - u.y) > 40:
        vy += 0.9 if u.flank > u.y else -0.9      # swing wide around the flank
        n = math.hypot(vx, vy)
        vx, vy = vx / n, vy / n
    gt = b["env"].get("gates")
    if gt:
        vx, vy = gate_steer(u, vx, vy, gt)
    u.x += vx * spd * dt
    u.y += vy * spd * dt
    if u.kind == "Cavalry":
        u.run += spd * dt
    u.face = 1 if vx >= 0 else -1

def fx_javelin(b, u, tg):
    if mute_sim or b.get("headless"):
        return
    try:
        spawn_fx(b, (u.x + tg.x) / 2.0, (u.y + tg.y) / 2.0 - 6, "spark", 1)
    except Exception:
        pass

def spear_list(b, side):
    c = b.get("_sp")
    if c is None or c[0] != int(b["t"] * 2):
        c = (int(b["t"] * 2), {"player": [u for u in b["units"] if u.alive and u.kind == "Spearmen" and u.side == "player"],
                               "enemy": [u for u in b["units"] if u.alive and u.kind == "Spearmen" and u.side == "enemy"]})
        b["_sp"] = c
    return c[1][side]

def ram_impact(u, tg, b, foes):
    # A charging horseman knocks men flat and stuns them. Braced pikes and shield walls resist.
    dx, dy = tg.x - u.x, tg.y - u.y
    n = math.hypot(dx, dy) or 1.0
    force = 1.0 + 0.04 * u.skill
    victims = [tg]
    for f in foes:
        if f is not tg and f.alive and not f.support and abs(f.x - tg.x) < 22 and abs(f.y - tg.y) < 22 and len(victims) < 4:
            victims.append(f)
    for i, f in enumerate(victims):
        res = 0.0
        if f.kind == "Spearmen" and f.sq and f.sq["order"] in ("HOLD", "SHIELD WALL"):
            res = 0.75                                  # braced pikes stop the horse
            if i == 0 and random.random() < 0.5:
                u.hp -= f.dmg * 0.8
                u.stun = 0.6
        elif f.shielded and f.sq and f.sq["order"] == "SHIELD WALL":
            res = 0.5
        elif f.kind == "Cavalry":
            res = 0.5
        chance = (0.85 if i == 0 else 0.45) * force * (1.0 - res)
        if random.random() < chance and f.state != "rout":
            f.down = 1.3 + random.random() * 0.8        # knocked over
            f.stun = 0.5
            k = 14.0 if i == 0 else 8.0
            f.x += dx / n * k
            f.y += dy / n * k * 0.5
            if len(b["sfx"]) < 40:
                b["sfx"].append("blade_flesh" if False else "blade_" + surface_for(f, False))
            b["effects"].append([f.x, f.y, 0.0, 1])
            if not mute_sim and settings["graphics"] != "LOW":
                spawn_fx(b, f.x, f.y - 4, "spark", 3)
    if u.hp <= 0 and u.alive:
        kill(u, b, tg)

def update_soldier(u, b, dt, foes, t):
    u.swing = max(0.0, u.swing - dt)
    u.hurt = max(0.0, u.hurt - dt)
    d = 1 if u.side == "player" else -1
    if u.state == "rout":
        u.x -= d * u.speed * 1.4 * dt
        u.face = -d
        if u.x < -40 or u.x > WORLD_W + 40:
            u.alive = False
            u.fled = True
        return
    if t < DEPLOY_TIME:
        move_to(u, u.home[0], u.home[1], u.speed * 2.4, dt)
        return
    if b["over"]:
        return
    if u.support:
        update_support(u, b, dt, foes, t)
        return
    if u.down > 0.0 or u.stun > 0.0:
        u.down = max(0.0, u.down - dt)
        u.stun = max(0.0, u.stun - dt)
        u.moving = False
        u.timer = max(u.timer, 0.3)
        return
    ox, oy = u.x, u.y
    if doctrine and u.side == "player" and u.kind in ("Infantry", "Spearmen", "Cavalry") and has_doc("survive") \
            and not u.leader and u.kind != "Commander":
        if u.hp < 0.3 * u.maxhp:
            u.pulled = True
        if u.pulled and survive_rear(u, b, dt, foes, d):
            return
    soldier_ai(u, b, dt, foes, t)
    cut = DISC_STAMINA[u.disc - 1]
    u.moving = math.hypot(u.x - ox, u.y - oy) > 0.05
    if u.moving:
        u.stam -= 1.4 * (1 - cut) * dt          # marching tires you out
    else:
        u.stam += (3.0 + (2.0 * b.get("support", 0.0) if u.side == "player" else 0.8)) * dt
    u.stam = clamp(u.stam, 5.0, 100.0)

def _sep_pair(u, o):
    dx, dy = u.x - o.x, u.y - o.y
    d2 = dx * dx + dy * dy
    if 0 < d2 < 100:
        dist = math.sqrt(d2)
        k = (10 - dist) * 0.25 / dist
        u.x += dx * k
        u.y += dy * k
        o.x -= dx * k
        o.y -= dy * k
    elif d2 == 0:
        u.x += random.uniform(-1, 1)
        u.y += random.uniform(-1, 1)

def separate_units(units, t):
    # Each close pair is visited once (own cell plus four forward neighbours). Cells are 10 wide, as is the push radius.
    grid = {}
    live = [u for u in units if u.alive]
    for u in live:
        if u.state != "rout":
            grid.setdefault((int(u.x // 10), int(u.y // 10)), []).append(u)
    gget = grid.get
    pair = _sep_pair
    for (cx, cy), cell in grid.items():
        n = len(cell)
        fwd = [c for c in (gget((cx + 1, cy)), gget((cx - 1, cy + 1)), gget((cx, cy + 1)), gget((cx + 1, cy + 1))) if c]
        for i in range(n):
            u = cell[i]
            ux, uy = u.x, u.y
            for j in range(i + 1, n):
                o = cell[j]
                if abs(o.x - ux) < 10 and abs(o.y - uy) < 10:
                    pair(u, o)
            for c in fwd:
                for o in c:
                    if abs(o.x - ux) < 10 and abs(o.y - uy) < 10:
                        pair(u, o)
    lo = -300 if t < DEPLOY_TIME else 4
    hi = WORLD_W + 300 if t < DEPLOY_TIME else WORLD_W - 4
    for u in live:
        if u.state == "rout":
            continue
        u.x = lo if u.x < lo else (hi if u.x > hi else u.x)
        u.y = 6 if u.y < 6 else (WORLD_H - 6 if u.y > WORLD_H - 6 else u.y)

def active_hp(b, side):
    return sum(u.hp for u in b["units"] if u.alive and u.side == side
               and not u.support and u.state != "rout")

def brought_survivors(b, friendly_dead):
    # Only the soldiers who were sent to this battle, not the whole army.
    st = b["start"]["player"]
    return {k: max(0, int(st.get(k, 0)) - int(friendly_dead.get(k, 0))) for k in ("Infantry", "Archers", "Spearmen", "Cavalry")}

def troops_left(b, side):
    n = sum(u.weight for u in b["units"] if u.alive and not u.fled
            and not u.support and u.side == side)
    return min(n, sum(b["start"][side].values()))

def check_battle_end(b):
    if b["over"] or b["t"] < DEPLOY_TIME:
        return
    pc = sum(1 for u in b["units"] if u.alive and not u.support
             and u.side == "player" and u.state != "rout") + wave_reserve(b, "player")
    ec = sum(1 for u in b["units"] if u.alive and not u.support
             and u.side == "enemy" and u.state != "rout") + wave_reserve(b, "enemy")
    p_frac = pc / float(b["n_units"]["player"])
    e_frac = ec / float(b["n_units"]["enemy"])
    outcome = None
    if pc == 0 or p_frac <= b["p_thresh"]:
        outcome = "RETREAT" if ((b["strategy"] == "RETREAT" or b["withdraw"]) and pc > 0) else "DEFEAT"
    elif mods["win"]:
        outcome = "VICTORY"
    elif ec == 0 or e_frac <= 0.2:
        outcome = "VICTORY"
    elif b["t"] > 240:
        outcome = "VICTORY" if active_hp(b, "player") >= active_hp(b, "enemy") else "DEFEAT"
    if outcome is None:
        return
    b["over"] = True
    b["outcome"] = outcome
    b["end_timer"] = 3.0
    loser = "enemy" if outcome == "VICTORY" else "player"
    for sd in ("player", "enemy"):
        w = (b.get("wave") or {}).get(sd)
        if w and w["res"]:
            for u in w["res"]:
                u.alive = True
                b["units"].append(u)
                u.sq["units"].append(u)
            w["res"] = []
    for u in b["units"]:
        if u.alive and u.side == loser:
            u.state = "rout"
    if not b.get("headless"):
        play_sound("victory" if outcome == "VICTORY" else "defeat", 0.8)
    notify({"VICTORY": "The enemy army is broken!", "DEFEAT": "Your army is routed!",
            "RETREAT": "Your army withdraws from the field."}[outcome], 4.0)

def battle_phase(b):
    if b["over"]:
        return "RESOLUTION"
    if b["t"] < DEPLOY_TIME:
        return "DEPLOYMENT"
    if not b["first_blood"]:
        return "ADVANCE"
    worst = max(b["dead_units"]["player"] / float(b["n_units"]["player"]),
                b["dead_units"]["enemy"] / float(b["n_units"]["enemy"]))
    return "BATTLE DEVELOPMENTS" if worst >= 0.3 else "ENGAGEMENT"

FX_CAP = {"LOW": 40, "MEDIUM": 150, "HIGH": 260}

def tile_terrain(x, y):
    try:
        return territories[y][x].get("terrain", "plains")
    except Exception:
        return "plains"

def make_env(terrain):
    rnd = random.Random(hash((terrain, random.random())))
    AF = (WORLD_W * WORLD_H) / float(BASE_W * BASE_H)
    n_tree = int({"forest": 54, "hills": 14, "marsh": 12, "plains": 24}.get(terrain, 24) * AF)
    n_rock = int({"hills": 30, "forest": 10, "marsh": 6, "plains": 12}.get(terrain, 12) * AF)
    env = {"terrain": terrain, "trees": [], "rocks": [], "bushes": [], "tufts": [], "ponds": []}
    for _ in range(n_tree):
        env["trees"].append((rnd.randint(20, WORLD_W - 20), rnd.randint(20, WORLD_H - 20),
                             rnd.randint(8, 15), rnd.random()))
    for _ in range(n_rock):
        env["rocks"].append((rnd.randint(20, WORLD_W - 20), rnd.randint(20, WORLD_H - 20),
                             rnd.randint(4, 9)))
    for _ in range(int(22 * AF)):
        env["bushes"].append((rnd.randint(20, WORLD_W - 20), rnd.randint(20, WORLD_H - 20),
                              rnd.randint(4, 7)))
    for _ in range(int(70 * AF)):
        env["tufts"].append((rnd.randint(10, WORLD_W - 10), rnd.randint(10, WORLD_H - 10)))
    if terrain == "marsh":
        for _ in range(int(7 * AF)):
            env["ponds"].append((rnd.randint(60, WORLD_W - 60), rnd.randint(60, WORLD_H - 60),
                                 rnd.randint(18, 40)))
    return env

def spawn_fx(b, x, y, kind, n=1, vx=0.0, vy=0.0):
    fx = b["fx"]
    cap = FX_CAP.get(settings["graphics"], 140)
    for _ in range(n):
        if len(fx) >= cap:
            del fx[:20]
        ang = random.uniform(0, 6.28)
        sp = random.uniform(4, 22) if kind == "dust" else random.uniform(20, 70)
        life = random.uniform(0.6, 1.2) if kind == "dust" else random.uniform(0.15, 0.35)
        fx.append([x + random.uniform(-3, 3), y + random.uniform(-2, 4),
                   math.cos(ang) * sp * 0.5 + vx, math.sin(ang) * sp * 0.3 + vy - 6,
                   0.0, life, kind, random.uniform(2.0, 4.5)])

def update_fx(b, dt):
    fx = b["fx"]
    for p in fx:
        p[0] += p[2] * dt
        p[1] += p[3] * dt
        p[4] += dt
    if fx and fx[0][4] > fx[0][5]:
        b["fx"] = [p for p in fx if p[4] < p[5]]
    elif len(fx) > 8:
        b["fx"] = [p for p in fx if p[4] < p[5]]

def emit_dust(b, dt):
    # Cavalry and charging troops kick up dust; marching columns raise a little on HIGH.
    if settings["graphics"] == "LOW" or b.get("headless") or mute_sim:
        return
    b["dust_t"] = b.get("dust_t", 0.0) + dt
    if b["dust_t"] < 0.14:
        return
    b["dust_t"] = 0.0
    hi = settings["graphics"] == "HIGH"
    k = 0
    for u in b["units"]:
        if not u.alive or u.support and u.kind != "Commander":
            continue
        lx = getattr(u, "lx", None)
        moved = lx is not None and (abs(u.x - lx[0]) + abs(u.y - lx[1])) > 3.0
        u.lx = (u.x, u.y)
        if not moved:
            continue
        if u.kind == "Cavalry" or getattr(u, "charge", False):
            spawn_fx(b, u.x, u.y + 4, "dust", 1, -u.face * 8)
            k += 1
        elif hi and random.random() < 0.15:
            spawn_fx(b, u.x, u.y + 5, "dust", 1)
            k += 1
        if k > 14:
            break

def battle_step(b, dt):
    update_fx(b, dt)
    emit_dust(b, dt)
    update_weather(b, dt)
    update_settle_heal(b, dt)
    update_backup(b, dt)
    check_backup(b, dt)
    update_waves(b, dt)
    update_leaders(b, dt)
    b["t"] += dt
    t = b["t"]
    units = b["units"]
    active = {"player": [], "enemy": []}
    for u in units:
        if u.alive and u.state != "rout":
            active[u.side].append(u)
    for u in units:
        if u.alive:
            update_soldier(u, b, dt, active["enemy" if u.side == "player" else "player"], t)
    update_arrows(b, dt, active)
    b["sep_flip"] = not b.get("sep_flip", False)
    if len(units) < 140 or b["sep_flip"]:                 # big fights push soldiers apart every second step
        separate_units(units, t)
    update_orders(b, dt)
    update_commanders(b, dt)
    update_formations(b, dt)
    add_prints(b, dt)
    if t >= DEPLOY_TIME:
        check_squad_breaks(b)
    for e in b["effects"][:]:
        e[2] += dt
        if e[2] > 0.35:
            b["effects"].remove(e)
    for c in b["corpses"]:
        c[4] -= dt
    if int(b["t"] * 4) % 40 == 0 and b["corpses"] and b["corpses"][0][4] <= 0:
        b["corpses"] = [c for c in b["corpses"] if c[4] > 0]
    if int(b["t"] * 2) % 20 == 0 and not b.get("pruned") == int(b["t"] * 2):
        b["pruned"] = int(b["t"] * 2)
        tt = b["t"]
        mk = b["marks"]
        fb, fp, fd = fade_for("blood_fade"), fade_for("print_fade"), fade_for("drop_fade")
        mk["blood"] = [m for m in mk["blood"] if tt - m[3] < fb]
        mk["prints"] = [m for m in mk["prints"] if tt - m[3] < fp]
        mk["drops"] = [m for m in mk["drops"] if tt - m[6] < fd]
        b["corpses"] = [c for c in b["corpses"] if c[4] > 0]
    b["volley_t"] += dt
    if b["volley_t"] >= 0.6:
        if b["volley"] >= 5:
            play_sound("volley", 0.5 + 0.5 * (1.0 - zoom_loudness()))   # louder when zoomed out
        b["volley"] = 0
        b["volley_t"] = 0.0
    check_battle_end(b)
    if b["over"]:
        b["end_timer"] -= dt

def run_battle_fast(b):
    # Used by the SKIP button: simulate the rest of the battle instantly and silently.
    global mute_sim
    mute_sim = True
    guard = 0
    while not (b["over"] and b["end_timer"] <= 0) and guard < 12000:
        battle_step(b, SIM_DT)
        guard += 1
    mute_sim = False
    del b["sfx"][:]

def update_battle(dt):
    global battle_acc, duck_timer
    b = battle
    if b is None or b["result"] is not None or battle_paused or b.get("spec"):
        return
    duck_timer = max(0.0, duck_timer - dt)
    battle_acc += dt * battle_speed
    steps = 0
    while battle_acc >= SIM_DT and steps < 10:
        battle_step(b, SIM_DT)
        battle_acc -= SIM_DT
        steps += 1
    if steps >= 10:
        battle_acc = 0.0
    flush_sfx(b)
    if b.get("pvp") and mp["on"]:
        mp_battle_tick(b, dt)
    if b["over"] and b["end_timer"] <= 0:
        finalize_battle(b)

def finalize_battle(b):
    global battle_report, ROSTER_READY
    if b["result"] is not None:
        return
    if b.get("scn"):
        finalize_scenario(b)
        return
    x, y = b["target"]
    tile = territories[y][x]
    outcome = b["outcome"]
    victory = outcome == "VICTORY"
    if b.get("pvp"):
        mp_pvp_finish(b, victory)
    friendly_dead, rewards, gear = {k: 0 for k in army}, [], []
    S = b.get("support", 0.0)
    saved, dead_ids, wounded, best = {}, [], 0, None
    ROSTER_READY = False
    for u in b["units"]:
        if u.side != "player" or u.support:
            continue
        if u.kills and (best is None or u.kills > best.kills):
            best = u
        for sid in u.sids:
            s = by_id(sid)
            if s is None:
                continue
            s["battles"] += 1
            s["kills"] += u.kills // max(1, len(u.sids))
            if u.dead:
                if random.random() < 0.12 + 0.30 * S + (0.12 if has_doc("survive") else 0.0) + (0.18 if has_doc("medic") else 0.0):
                    s["inj"] = min(100.0, 80.0 + random.random() * 15)
                    saved[(u.kind, u.rank)] = saved.get((u.kind, u.rank), 0) + 1
                    wounded += 1
                else:
                    dead_ids.append(sid)
            else:
                loss = 1.0 - clamp(u.hp / max(1.0, u.maxhp), 0.0, 1.0)
                s["inj"] = min(100.0, s["inj"] + loss * 75.0 * random.uniform(0.6, 1.2))
    grant_battle_xp(b, victory, rewards)
    merc_after_battle(victory)
    gone = set(dead_ids)
    roster[:] = [s for s in roster if s["id"] not in gone]
    for (kind, rank), n in b["dead_r"]["player"].items():
        n_eff = max(0, n - saved.get((kind, rank), 0))
        friendly_dead[kind] += remove_soldiers(kind, rank, n_eff)
    # Survivors can earn promotions; Ranks 6-8 can only be won in battle.
    promo = {}
    for u in b["units"]:
        if u.side != "player" or u.support or u.dead or u.rank >= 8:
            continue
        p = PROMO_BASE[u.rank] * (1.0 + 0.6 * u.kills) * (1.0 if victory else 0.4)
        if random.random() < min(p, 0.6):
            n = min(u.weight, ranks[u.kind][u.rank])
            if n > 0:
                ranks[u.kind][u.rank] -= n
                ranks[u.kind][u.rank + 1] += n
                promo[(u.kind, u.rank + 1)] = promo.get((u.kind, u.rank + 1), 0) + n
    ROSTER_READY = True
    sync_army()
    owned = list(inventory.keys())
    loot_m = b.get("loot", 1.0)
    if victory and b.get("relief"):
        tile["raid"] = 0.0
        tile["invade"] = False
        if mp["on"]:
            mp_invasion_resolved(tile, False)
        g = int(40 * loot_m + tile["raid_strength"] * 2)
        resources["Gold"] += g
        rewards.insert(0, f"Blockade of {tile['name']} broken: +{g} gold from the raiders' camp")
        n_dmg, lo, hi = random.randint(0, 1), 5, 20
    elif victory:
        tile["owner"] = 1
        tile["faction"] = "Realm"
        tile["raid"] = 0.0
        if mp["on"]:
            mp_captured(tile, bool(b.get("pvp")))
        supplies_text = seed_supplies(tile)
        tile["gold"] = int(tile["gold"] * 1.5 * loot_m)
        resources["Gold"] += tile["gold"]
        resources["Food"] += tile["food"]
        resources["Wood"] += 20
        resources["Stone"] += 10
        resources["Iron Ore"] += 5
        rewards.insert(0, f"Captured {tile['name']}: +{tile['gold']} gold, "
                          f"+{tile['food']} food, +20 wood, +10 stone, +5 iron ore")
        rewards.insert(1, supplies_text)
        tile["name"] = random.choice(["Westmarch", "Eastwatch", "Greenfields", "Highlands"])
        tile["gold"] = max(10, int(tile["gold"] / max(1.0, 1.5 * loot_m)))
        n_dmg, lo, hi = random.randint(0, 2), 5, 25
    if victory:
        # Ransom: the beaten enemy who could not get away are taken prisoner and bought back.
        caught = [u for u in b["units"] if u.side == "enemy" and u.alive and u.state == "rout" and not u.fled]
        taken = [u for u in caught if random.random() < 0.45]
        if taken:
            gold = int(sum((8 + 7 * u.rank) * (1 if not u.support else 6) for u in taken) * b.get("loot", 1.0))
            resources["Gold"] += gold
            rewards.append(f"Ransom: {len(taken)} prisoners bought back for {gold} gold")
        if used_capacity() < rack_capacity and random.random() < 0.65:
            loot = [n for n in ITEMS if ITEMS[n][1] <= max(1, tech_tier)]
            if loot:
                name = random.choice(loot)
                add_item(name, 1, random.randint(35, 85), "Captured")
                rewards.append("Captured equipment: " + name)
    elif outcome == "RETREAT":
        n_dmg, lo, hi = random.randint(0, 1), 5, 15
    else:
        n_dmg, lo, hi = random.randint(1, 3), 10, 35
    for (kind, r), n in sorted(promo.items()):
        rewards.append(f"{n} {kind} promoted to {RANK_SHORT[r]} (Rank {r})")
    award_commander_xp(b, victory, rewards)
    if b["fallen"]["player"]:
        knights = any(u.alive and u.protect and u.side == "player" for u in b["units"])
        rewards.append("Your commander fell, but knights saved the banner."
                       if (victory and knights) else "Your commander fell in battle.")
    if b["fallen"]["enemy"]:
        rewards.append("You slew the enemy commander.")
    hurt_n = sum(1 for s in roster if s["inj"] >= 30)
    if hurt_n:
        rewards.append(f"{hurt_n} soldiers are wounded and need time to heal.")
    if wounded:
        rewards.append(f"{wounded} soldiers were pulled from the field alive.")
    if best is not None:
        rewards.append(f"Best fighter: {best.name} ({best.kills} kills).")
    for name in random.sample(owned, min(len(owned), n_dmg)):
        line = damage_inventory_item(name, random.randint(lo, hi))
        if line:
            gear.append(line)
    if outcome == "DEFEAT":
        gear += damage_buildings(random.randint(1, 2), 10, 25)
    b["result"] = {
        "outcome": outcome, "name": b["name"],
        "friendly_dead": friendly_dead, "enemy_dead": dict(b["dead"]["enemy"]),
        "survivors": brought_survivors(b, friendly_dead), "rewards": rewards, "gear": gear,
        "time": b["t"]
    }
    battle_report = b["result"]

# -------------------- BATTLE CAMERA -------------------------

def reset_camera():
    cam["x"] = WORLD_W / 2.0
    cam["y"] = WORLD_H / 2.0
    cam["zoom"] = min(FIELD.w / 2250.0, FIELD.h / 900.0)

def zoom_camera(factor):
    cam["zoom"] = clamp(cam["zoom"] * factor, 0.2, 3.0)

def pan_camera(dx, dy):
    cam["x"] = clamp(cam["x"] + dx, 0, WORLD_W)
    cam["y"] = clamp(cam["y"] + dy, 0, WORLD_H)

def w2s(wx, wy):
    z = cam["zoom"]
    return (FIELD.centerx + (wx - cam["x"]) * z,
            FIELD.centery + (wy - cam["y"]) * z)

# -------------------- COMMANDER AI --------------------------
# The commander alone chooses the battle plan and gives every order.
# Tactics rating T (1-10): a better commander thinks faster, knows more
# orders, makes fewer random mistakes and scouts the enemy more accurately.

STRAT_MOD = {
    "SHIELD WALL": {"hp": {"Infantry": 0.2, "Spearmen": 0.2}},
    "SPEAR HEDGE": {"dmg": {"Spearmen": 0.25}, "hp": {"Spearmen": 0.1}},
    "FLANKING": {"dmg": {"Cavalry": 0.3}},
    "ARCHER LINE": {"dmg": {"Archers": 0.25}},
    "RESERVE": {}, "RETREAT": {}
}

def player_tactics():
    return int(clamp(commander["level"], 1, 10))

def enemy_tactics(strength):
    return int(clamp(strength // 6, 1, 8))

def tactics_of(b, side):
    # Tactics rating in force right now (0 while no officer is in command).
    t = b["tac"][side]
    if b["fallen"][side]:
        if not b["repl_done"][side]:
            return 0
        t = max(1, t - 3)
    return t

def tactics_label(t):
    return ["Raw", "Novice", "Novice", "Capable", "Capable", "Skilled", "Skilled",
            "Veteran", "Veteran", "Master", "Legendary"][int(clamp(t, 0, 10))]

def choose_strategy(T, shares, ratio):
    # Pre-battle plan. Scouting is noisy; a better commander reads the field better.
    err = max(0.05, 0.35 - 0.03 * T)
    est = clamp(ratio * random.gauss(1.0, err), 0.05, 5.0)
    scores = {}
    for name, mod in STRAT_MOD.items():
        gain = 0.0
        for k, v in mod.get("hp", {}).items():
            gain += v * shares.get(k, 0.0) * 0.8
        for k, v in mod.get("dmg", {}).items():
            gain += v * shares.get(k, 0.0) * 1.2
        scores[name] = gain
    scores["RESERVE"] = 0.04 + (0.05 if est > 1.2 else 0.0)
    scores["RETREAT"] = 0.25 if (est < 0.3 and T >= 5) else -1.0
    noise = max(0.01, 0.12 - 0.01 * T)
    for k in scores:
        scores[k] += random.gauss(0.0, noise)
    if T < 3:
        scores["RETREAT"] = -1.0
    return max(scores, key=scores.get)

def apply_strategy_mods(strat, T, hp_m, dmg_m):
    s = 0.5 + 0.08 * T
    mod = STRAT_MOD.get(strat, {})
    for k, v in mod.get("hp", {}).items():
        hp_m[k] *= 1.0 + v * s
    for k, v in mod.get("dmg", {}).items():
        dmg_m[k] *= 1.0 + v * s
    if strat == "RETREAT":
        for k in dmg_m:
            dmg_m[k] *= 0.6

def issue_order(b, side, who, order):
    if b is None or b["over"] or b["result"] is not None:
        return False
    sqs = b["squads"][side]
    targets = list(sqs.values()) if who == "ALL" else ([who] if isinstance(who, dict) else ([sqs[who]] if who in sqs else []))
    targets = [s for s in targets if not s["routed"] and squad_center(s)[0] is not None
               and s["order"] != order
               and not (s["pending"] and s["pending"]["order"] == order)]
    if not targets:
        return False
    cl = b["cmd"][side]
    cmd = cl["Commander"]
    if cmd.alive:
        cmd.gesture = 0.8
        ox, oy = cmd.x, cmd.y
    else:
        bn = banner_of(b, side)
        ox, oy = (bn["x"], bn["y"]) if bn else (cmd.x, cmd.y)
    if cl["Musician"].alive:
        play_sound("m_" + order, 1.0 if side == "player" else 0.3)
        if order == "CHARGE":
            play_sound("roar", 0.8 if side == "player" else 0.4)
    for sq in targets:
        sq["pending"] = {"order": order, "left": 0.5 + order_delay(b, sq)}
        cx, cy = squad_center(sq)
        b["signals"].append({"x0": ox, "y0": oy, "x1": cx, "y1": cy,
                             "t0": b["t"] + 0.2, "dur": 0.6, "color": ORDER_COLORS[order]})
    if side == "player":
        who_txt = "all squads" if who == "ALL" else (who["kind"] + (" (second army)" if who.get("backup") else "") if isinstance(who, dict) else who)
        b["log"].append((b["t"], f"{order} -> {who_txt}" + (f" ({b['why_now']})" if b.get("why_now") else "")))
        del b["log"][:-6]
    return True

REPERTOIRE_FALLBACK = {"SHIELD WALL": "HOLD", "FLANK": "ADVANCE", "RETREAT": "HOLD"}

def repertoire(T):
    rep = ["ADVANCE", "HOLD", "CHARGE"]
    if T >= 3:
        rep += ["SHIELD WALL", "RETREAT"]
    if T >= 5:
        rep += ["FLANK"]
    return rep

def nearest_foe_dist(sq, foes):
    cx, cy = squad_center(sq)
    if cx is None or not foes:
        return 9999.0
    best = 9e9
    for f in foes:
        d = (f.x - cx) ** 2 + (f.y - cy) ** 2
        if d < best:
            best = d
    return math.sqrt(best)

def read_battle(b, side, foes):
    # What a thinking commander sees: who is in the enemy line and how well covered everybody is.
    def w(us):
        return sum(u.weight for u in us)
    tot = max(1.0, w(foes))
    mel = [u for u in foes if u.kind in ("Infantry", "Spearmen")]
    mine = [u for u in b["units"] if u.side == side and u.alive and u.state != "rout" and not u.support]
    mm = [u for u in mine if u.kind in ("Infantry", "Spearmen")]
    foe_side = "enemy" if side == "player" else "player"
    fsq = [s for s in b["squads"][foe_side].values()]
    routed = sum(1 for s in fsq if s["routed"]) / float(max(1, len(fsq)))
    scn = b.get("scn")
    defending = side == "player" and (bool(b.get("relief")) or bool(
        scn and (scn.get("kind") in ("blockade", "invasion", "ambush") or scn.get("mission") == "Relieve")))
    return {"arch": w([u for u in foes if u.kind == "Archers"]) / tot,
            "cav": w([u for u in foes if u.kind == "Cavalry"]) / tot,
            "eshield": w([u for u in mel if u.shielded]) / max(1.0, w(mel)),
            "mshield": w([u for u in mm if u.shielded]) / max(1.0, w(mm)),
            "routed": routed, "defending": defending, "n_mine": len(mine)}

def smart_order(b, side, sq, T, ratio, foes, foe_sqs, rd):
    # Returns (order, forced, reason). Forced orders override the historical tactic.
    kind = sq["kind"]
    t = b["t"]
    dist = nearest_foe_dist(sq, foes)
    cav = foe_sqs.get("Cavalry")
    # A broken enemy is chased down.
    if T >= 3 and rd["routed"] >= 0.5 and kind != "Archers":
        return "CHARGE", True, "pursuing the broken enemy"
    # Horsemen coming: pikes hold, shields close up.
    if cav and not cav["routed"] and rd["cav"] >= 0.15 and kind in ("Spearmen", "Infantry"):
        cd = nearest_foe_dist(sq, [u for u in cav["units"] if u.alive])
        if cd < 240:
            if kind == "Infantry" and T >= 3 and rd["mshield"] > 0.4:
                return "SHIELD WALL", True, "enemy horse close: shields up"
            return "HOLD", True, "enemy horse close: pikes hold"
    # Defending your own land: let them break on the line and the cover; do not stalemate for ever.
    if rd["defending"] and T >= 2 and ratio >= 0.6 and t < 60 and kind in ("Infantry", "Spearmen") \
            and dist > 120:
        return "HOLD", False, "defending: hold the line"
    # Heavy enemy archers: stand still behind shields and let horse hunt the bowmen, or close fast.
    if rd["arch"] >= 0.3 and kind in ("Infantry", "Spearmen") and T >= 3:
        mycav = b["squads"][side].get("Cavalry")
        if mycav and not mycav["routed"] and T >= 4 and rd["mshield"] >= 0.4 and t < 45 and dist > 90:
            return "SHIELD WALL", False, "arrows incoming: shields up while horse hunt the archers"
        if dist > 90 and ratio >= 0.9:
            return "CHARGE", False, "closing fast under the arrows"
    if kind == "Cavalry" and rd["arch"] >= 0.25 and T >= 4 and t > 8:
        return "CHARGE", False, "ride down the archers"
    # Archers shoot from behind the shield line when there is one.
    if kind == "Archers" and T >= 3 and rd["mshield"] >= 0.4 and dist < UNIT_STATS["Archers"]["range"] * 1.15:
        return "HOLD", False, "bowmen shoot from behind the shields"
    return None, False, None

def kind_is_mobile(sq):
    return sq["kind"] in ("Infantry", "Cavalry")

def local_ratio(sq, foes, reach=230.0):
    cx, cy = squad_center(sq)
    if cx is None:
        return 1.0
    mine = sum(u.hp for u in sq["units"] if u.alive and u.state != "rout")
    near = sum(f.hp for f in foes if abs(f.x - cx) < reach and abs(f.y - cy) < reach)
    return mine / max(1.0, near) if near > 0 else 9.0

def desired_order(b, side, sq, T, ratio, foes, foe_sqs):
    o = desired_order_raw(b, side, sq, T, ratio, foes, foe_sqs)
    if o is None or T < 1 or b["t"] < DEPLOY_TIME + 3:
        return o
    kind = sq["kind"]
    alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
    n = len(alive)
    dist = nearest_foe_dist(sq, foes)
    lr = local_ratio(sq, foes)
    forced = b.get("why_now")
    # Two squads of one kind get two jobs: the first charges, the second swings round the flank.
    if sq.get("idx") == 2 and side and kind_is_mobile(sq) and ratio >= 0.9 and o in ("CHARGE", "ADVANCE") and not sq.get("backup"):
        if not b.get("convoy_pos"):
            b["why_now"] = f"squad {sq['num']} swings round the flank while the first holds the front"
            o = "FLANK"
    # Convoy escorts guard the wagons; they do not chase while help is on the way.
    scn = b.get("scn")
    if side == "player" and scn and scn.get("kind") == "ambush" and b.get("convoy_pos") and not sq.get("backup"):
        pending = any(not p["arrived"] for p in b.get("backup", ()))
        if (pending or ratio < 1.5) and o in ("CHARGE", "FLANK", "ADVANCE"):
            b["why_now"] = "guard the wagons until backup arrives" if pending else "guard the wagons"
            return "SHIELD WALL" if (kind in ("Infantry", "Spearmen") and ratio < 1.0) else "HOLD"
    # Know your own numbers: a handful of spearmen or infantry never go in alone against a crowd.
    if kind in ("Spearmen", "Infantry") and n <= 4 and o in ("CHARGE", "FLANK", "ADVANCE") and dist < 320 \
            and lr < 1.3 and ratio < 2.2:
        b["why_now"] = f"only {n} {kind.lower()} left: hold with the main line"
        return "HOLD"
    if kind == "Cavalry" and n <= 3 and o in ("CHARGE", "FLANK") and lr < 1.0:
        b["why_now"] = "too few horse to charge alone"
        return "HOLD"
    # Squads help each other: an idle squad goes to the aid of a neighbour that is being overrun.
    if T >= 3 and kind in ("Infantry", "Spearmen", "Cavalry") and o in ("HOLD", "SHIELD WALL") and lr >= 1.1 \
            and not sq.get("backup") and b["t"] > DEPLOY_TIME + 10:
        cx, cy = squad_center(sq)
        for other in b["squads"][side].values():
            if other is sq or other["routed"] or other["kind"] == "Archers":
                continue
            ox, oy = squad_center(other)
            if ox is None or abs(ox - cx) + abs(oy - cy) > 360:
                continue
            if local_ratio(other, foes) < 0.6 and nearest_foe_dist(other, foes) < 120:
                b["why_now"] = "squad %s is outnumbered: go to its aid" % other.get("num", "?")
                return "ADVANCE"
    # A squad swamped by a crowd while the whole army is not winning pulls back to the line.
    if T >= 3 and kind in ("Infantry", "Spearmen") and o in ("ADVANCE", "CHARGE") and lr < 0.4 and ratio < 0.9 \
            and n >= 4 and dist < 140:
        b["why_now"] = "swamped: close the shields and wait for the line"
        return "SHIELD WALL"
    # A weak enemy is attacked, not admired.
    if not forced and kind != "Archers" and o in ("HOLD", "SHIELD WALL") and ratio >= 1.35 and lr >= 1.4 \
            and dist < 420 and T >= 2:
        b["why_now"] = "the enemy is weak: press the attack"
        return "CHARGE"
    if not forced and kind == "Archers" and o == "HOLD" and ratio >= 1.5 and dist > 200 and T >= 2:
        b["why_now"] = "close the range on a weaker enemy"
        return "ADVANCE"
    return o

def desired_order_raw(b, side, sq, T, ratio, foes, foe_sqs):
    kind = sq["kind"]
    t = b["t"]
    alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
    if not alive:
        return None
    dist = nearest_foe_dist(sq, foes)
    # Reinforcements at an ambush attack the raiders; only the escort guards the wagons.
    if sq.get("backup") and side == "player" and b.get("convoy_pos"):
        b["why_now"] = "reinforcements attack while the escort guards the wagons"
        if kind == "Cavalry":
            return "CHARGE"
        return "CHARGE" if (kind == "Infantry" and dist < 300) else "ADVANCE"
    # Protect a squad that is close to breaking.
    idx = int(clamp(round(sq["disc"]) - 1, 0, 9))
    thr = DISC_BREAK[idx]
    dead_frac = 1.0 - len(alive) / float(sq["start"])
    if T >= 4 and thr is not None and sq["start"] >= 3 and dead_frac > thr * 0.75:
        return "RETREAT"
    if T >= 6 and sum(u.stam for u in alive) / len(alive) < 30 and dist > 120:
        return "HOLD"                                  # rest tired troops
    if kind == "Cavalry" and T >= 2:
        cs = cavalry_safety(b, side, sq, foes, ratio, T)
        if cs:
            b["why_now"] = "horse must not stand in the enemy's reach"
            return cs
    o = tactic_order(b, side, sq, T, ratio, foes, foe_sqs) or style_order(b, side, sq, T, ratio, foes, foe_sqs)
    rd = b.get("read", {}).get(side)
    b["why_now"] = None
    if rd and T >= 2 and F["smart"]:
        so, forced, why = smart_order(b, side, sq, T, ratio, foes, foe_sqs, rd)
        if so and (forced or not o):
            b["why_now"] = why
            return so
    if o:
        return o
    if kind == "Spearmen":
        cav = foe_sqs.get("Cavalry")
        if cav and not cav["routed"]:
            cd = nearest_foe_dist(sq, [u for u in cav["units"] if u.alive])
            if cd < 260:
                return "HOLD"
        return "SHIELD WALL" if (ratio < 0.8 and dist < 150) else "ADVANCE"
    if kind == "Infantry":
        if ratio < 0.8 and dist < 150:
            return "SHIELD WALL"
        if ratio > 1.1 and 50 < dist < 280:
            return "CHARGE"
        return "ADVANCE"
    if kind == "Archers":
        if T >= 5:
            return "ADVANCE" if (dist < 110 or dist > 260) else "HOLD"     # shoot from the spot, kite when pressed
        return "ADVANCE"
    if kind == "Cavalry":
        if T >= 7:
            inf = b["squads"][side].get("Infantry")
            engaged = inf is None or nearest_foe_dist(inf, foes) < 90
            if not engaged and t < 30:
                return "HOLD"
            if t < 60:
                return "FLANK"
            return "CHARGE"
        if T >= 5:
            return "FLANK"
        return "CHARGE" if ratio > 1.0 else "ADVANCE"
    return "ADVANCE"

def commander_think(b, side):
    T = tactics_of(b, side)
    if T <= 0:
        return
    foe_side = "enemy" if side == "player" else "player"
    dead_now = sum(b["dead"]["player"].values()) + sum(b["dead"]["enemy"].values())
    st = b.setdefault("stale", {})
    if st.get(side, (None, 0))[0] != dead_now:
        st[side] = (dead_now, b["t"])
    elif b["t"] - st[side][1] > 40 and b["t"] > DEPLOY_TIME + 40 and not b["withdraw"] \
            and not (side == "player" and b.get("convoy_pos")):
        st[side] = (dead_now, b["t"])                       # deadlock: break it
        r0 = active_hp(b, side) / max(1.0, active_hp(b, foe_side))
        issue_order(b, side, "ALL", "CHARGE" if r0 >= 1.0 else "ADVANCE")
        if side == "player":
            b["why_now"] = None
            b["log"].append((b["t"], "Stalemate: the commander orders the line forward."))
        return
    foes = [u for u in b["units"] if u.side == foe_side and u.alive
            and u.state != "rout" and not u.support]
    mine = active_hp(b, side)
    theirs = max(1.0, active_hp(b, foe_side))
    ratio = mine / theirs
    b.setdefault("read", {})[side] = read_battle(b, side, foes)
    # Whole-army withdrawal: only a skilled player commander calls it.
    # A smart commander also saves his men from a lost fight, but never abandons land he is defending.
    if side == "player" and T >= (4 if F["wd"] else 6) and ratio < (0.4 if T >= 6 else 0.3) and b["t"] > 20 \
            and not b["withdraw"] and not (T < 6 and b["read"][side]["defending"]):
        b["withdraw"] = True
        b["p_thresh"] = max(b["p_thresh"], 0.6)
        issue_order(b, side, "ALL", "RETREAT")
        notify("The commander calls a withdrawal!", 3.0)
        return
    if b["withdraw"] and side == "player":
        return
    eps = clamp(0.6 - 0.055 * T, 0.03, 0.6)
    rep = repertoire(T)
    foe_sqs = b["squads"][foe_side]
    for sq in b["squads"][side].values():
        if sq["routed"]:
            continue
        if b["t"] - sq["order_t"] < 3.0 and sq["pending"] is None:
            continue
        order = desired_order(b, side, sq, T, ratio, foes, foe_sqs)
        if order is None:
            continue
        if order not in rep:
            order = REPERTOIRE_FALLBACK.get(order, "ADVANCE")
            b["why_now"] = None
        if random.random() < eps and not (sq.get("backup") and side == "player" and b.get("convoy_pos")):
            order = random.choice(rep)               # a lapse of judgement (never for relief troops at an ambush)
            b["why_now"] = None
        issue_order(b, side, sq, order)
        b["why_now"] = None

def update_commanders(b, dt):
    if b["t"] < DEPLOY_TIME + 0.5:
        return
    for side in ("player", "enemy"):
        b["think"][side] -= dt
        if b["think"][side] <= 0:
            T = max(1, tactics_of(b, side))
            b["think"][side] = max(1.0, 7.5 - 0.65 * T)
            commander_think(b, side)

def award_commander_xp(b, victory, rewards):
    gain = (3 if victory else 1) + (2 if b["fallen"]["enemy"] else 0)
    commander["xp"] += gain
    rewards.append(f"{commander['name']} gains {gain} experience.")
    while commander["level"] < 10 and commander["xp"] >= 3 * commander["level"]:
        commander["xp"] -= 3 * commander["level"]
        commander["level"] += 1
        rewards.append(f"{commander['name']} reaches level {commander['level']}: "
                       f"{tactics_label(commander['level'])} tactics.")
    if commander["level"] >= 10:
        commander["xp"] = 0

# -------------------- 5.3: TACTICS, COMMANDER STYLES, SKILL & DISCIPLINE XP ----

STYLE_LIST = ["Flank-Heavy", "Headhunter", "Attrition & Supply", "Shock & Breakthrough",
              "Missile-First", "Ambush & Terrain", "Counter-Puncher", "Opportunist",
              "Disciplined Anchor"]

STYLES = {
    "Flank-Heavy": {"info": "Holds fast cavalry back to sweep the flanks and hit rears.",
                    "tactics": ["Double Envelopment", "Pincer Movement", "Rolling Flank", "Oblique Order"]},
    "Headhunter": {"info": "Sends elites and volleys straight at the enemy commander.",
                   "tactics": ["Counter-Charge", "Hammer and Anvil", "Night / Dawn Surprise"]},
    "Attrition & Supply": {"info": "Avoids pitched charges: wagons, delay and high ground.",
                           "tactics": ["Wagenburg", "Chevauchee / Fabian Delay", "Defense in Depth"]},
    "Shock & Breakthrough": {"info": "Stacks elites in the centre to punch through in one blow.",
                             "tactics": ["Counter-Charge", "Hammer and Anvil", "Night / Dawn Surprise"]},
    "Missile-First": {"info": "Softens the enemy with volleys; melee only after the line breaks.",
                      "tactics": ["Skirmish Screen & Volley", "Crossing the T / Funnel", "Wagenburg"]},
    "Ambush & Terrain": {"info": "Fights from forests, hills and marsh; hates open plains.",
                         "tactics": ["Ambush from Dead Ground", "False Gap / Lure the Center", "Feigned Retreat"]},
    "Counter-Puncher": {"info": "Holds a shield wall, lets the foe tire, then hits with fresh reserves.",
                        "tactics": ["Defense in Depth", "Counter-Charge", "Crossing the T / Funnel"]},
    "Opportunist": {"info": "Raids weak flanks and chases routers for ransom and salvage.",
                    "tactics": ["Feigned Retreat", "Pincer Movement", "Rolling Flank"]},
    "Disciplined Anchor": {"info": "Rigid geometry. Closes gaps and ignores feigned retreats.",
                           "tactics": ["Oblique Order", "Defense in Depth", "Wagenburg"]},
}

# name: (minimum commander T, fit(shares, ratio, terrain), one-line description)
def _sh(s, k):
    return s.get(k, 0.0)

TACTICS = {
    "Feigned Retreat": (5, lambda s, r, t: 2 * _sh(s, "Cavalry") + _sh(s, "Infantry"),
                        "Pretend to break, then turn on the pursuers."),
    "Hammer and Anvil": (3, lambda s, r, t: 3 * _sh(s, "Cavalry") + _sh(s, "Infantry") + _sh(s, "Spearmen"),
                         "Foot hold the line; cavalry strike the rear."),
    "Chevauchee / Fabian Delay": (2, lambda s, r, t: 0.7 if r < 0.9 else 0.1,
                                  "Avoid the big fight; harass and wear them down."),
    "Double Envelopment": (6, lambda s, r, t: 3 * _sh(s, "Cavalry") if r > 0.9 else 0.1,
                           "Centre holds while both flanks close (Cannae)."),
    "Wagenburg": (2, lambda s, r, t: 1.5 * _sh(s, "Archers") + (0.4 if r < 1.0 else 0.0),
                  "A wagon fort: strong defence, archers behind cover."),
    "Ambush from Dead Ground": (3, lambda s, r, t: 0.6 if t in ("forest", "hills", "marsh") else 0.1,
                                "Wait unseen, then burst out together."),
    "Oblique Order": (7, lambda s, r, t: _sh(s, "Infantry"),
                      "Strong wing attacks; the other wing refuses."),
    "Pincer Movement": (4, lambda s, r, t: 2 * _sh(s, "Cavalry") + 0.5 * _sh(s, "Infantry") if r > 0.9 else 0.1,
                        "Both wings squeeze the enemy centre."),
    "False Gap / Lure the Center": (5, lambda s, r, t: _sh(s, "Infantry") + 1.5 * _sh(s, "Cavalry"),
                                    "Open a gap in the middle to draw them in."),
    "Rolling Flank": (6, lambda s, r, t: 2.5 * _sh(s, "Cavalry"),
                      "Wing after wing sweeps round in sequence."),
    "Defense in Depth": (4, lambda s, r, t: 1.5 * _sh(s, "Spearmen") + 0.8 * _sh(s, "Archers"),
                         "Layered lines; fall back and absorb."),
    "Counter-Charge": (3, lambda s, r, t: 1.5 * _sh(s, "Cavalry") + (0.3 if r < 1.0 else 0.0),
                       "Meet their charge with one of your own."),
    "Skirmish Screen & Volley": (2, lambda s, r, t: 2.5 * _sh(s, "Archers"),
                                 "Skirmishers and volleys before the lines meet."),
    "Night / Dawn Surprise": (3, lambda s, r, t: 0.35,
                              "A sudden assault at the start of the battle."),
    "Crossing the T / Funnel": (5, lambda s, r, t: 1.5 * _sh(s, "Archers") + (0.5 * _sh(s, "Infantry") if r < 1.1 else 0.0),
                                "Hold a chokepoint where all shots converge."),
}

TACTIC_MOD = {
    "Feigned Retreat": {"dmg": {"Cavalry": 0.08}},
    "Hammer and Anvil": {"dmg": {"Cavalry": 0.12}},
    "Chevauchee / Fabian Delay": {"dmg": {"Archers": 0.08, "Cavalry": 0.05}},
    "Double Envelopment": {"dmg": {"Cavalry": 0.10}},
    "Wagenburg": {"hp": {"Infantry": 0.12, "Spearmen": 0.12, "Archers": 0.12}, "dmg": {"Archers": 0.10}},
    "Ambush from Dead Ground": {"dmg": {"Infantry": 0.10, "Spearmen": 0.10, "Archers": 0.10, "Cavalry": 0.10}},
    "Oblique Order": {"dmg": {"Infantry": 0.06}},
    "Pincer Movement": {"dmg": {"Cavalry": 0.10, "Infantry": 0.04}},
    "False Gap / Lure the Center": {"dmg": {"Cavalry": 0.10}},
    "Rolling Flank": {"dmg": {"Cavalry": 0.06, "Infantry": 0.03}},
    "Defense in Depth": {"hp": {"Infantry": 0.10, "Spearmen": 0.10}},
    "Counter-Charge": {"dmg": {"Cavalry": 0.08, "Infantry": 0.08}},
    "Skirmish Screen & Volley": {"dmg": {"Archers": 0.12}},
    "Night / Dawn Surprise": {},
    "Crossing the T / Funnel": {"dmg": {"Archers": 0.15}},
}

STYLE_MOD = {
    "Flank-Heavy": {"dmg": {"Cavalry": 0.08}},
    "Headhunter": {},
    "Attrition & Supply": {"hp": {"Infantry": 0.08, "Spearmen": 0.08, "Archers": 0.08, "Cavalry": 0.08}},
    "Shock & Breakthrough": {},
    "Missile-First": {"dmg": {"Archers": 0.12}},
    "Ambush & Terrain": {},
    "Counter-Puncher": {"hp": {"Infantry": 0.10, "Spearmen": 0.10}},
    "Opportunist": {"dmg": {"Cavalry": 0.05}},
    "Disciplined Anchor": {},
}

FACTION_STYLES = {
    "Bandits": ["Opportunist", "Ambush & Terrain", "Flank-Heavy"],
    "Tribes": ["Ambush & Terrain", "Flank-Heavy", "Shock & Breakthrough"],
    "Free Folk": ["Counter-Puncher", "Disciplined Anchor", "Missile-First"],
    "Kingdom": STYLE_LIST,
    "Realm": STYLE_LIST,
}
SCN_STYLE = {"ambush": "Counter-Puncher", "blockade": "Disciplined Anchor",
             "invasion": "Attrition & Supply", "legion": "Shock & Breakthrough"}

def pick_style(faction):
    return random.choice(FACTION_STYLES.get(faction, STYLE_LIST))

def choose_tactic(T, style, shares, ratio, terrain):
    pref = STYLES.get(style, {}).get("tactics", [])
    scores = {}
    for name, (need, fit, _d) in TACTICS.items():
        if T < need:
            continue
        sc = fit(shares, ratio, terrain)
        if name in pref:
            sc += 0.55
        sc += random.gauss(0.0, max(0.03, 0.25 - 0.02 * T))
        scores[name] = sc
    if not scores:
        return None
    return max(scores, key=scores.get)

def add_mods(hp_m, dmg_m, mod, T, scale=1.0):
    s = (0.5 + 0.08 * T) * scale
    for k, v in mod.get("hp", {}).items():
        hp_m[k] *= 1.0 + v * s
    for k, v in mod.get("dmg", {}).items():
        dmg_m[k] *= 1.0 + v * s

def style_terrain_mult(style, terrain):
    if style != "Ambush & Terrain":
        return 1.0
    return 1.10 if terrain in ("forest", "hills", "marsh") else 0.94

def tactic_order(b, side, sq, T, ratio, foes, foe_sqs):
    # The commander's plan, expressed as orders. Returns None to fall back to defaults.
    tac = b["tactic"][side]
    style = b["style"][side]
    foe_side = "enemy" if side == "player" else "player"
    anchored = b["style"][foe_side] == "Disciplined Anchor"
    kind = sq["kind"]
    t = b["t"] - DEPLOY_TIME
    dist = nearest_foe_dist(sq, foes)
    inf = kind in ("Infantry", "Spearmen")
    cav = kind == "Cavalry"
    arc = kind == "Archers"
    if tac == "Feigned Retreat":
        if cav or kind == "Infantry":
            ph = (t - 18.0) % 34.0
            if t < 18:
                return "HOLD" if cav else "ADVANCE"
            if ph < 9 and not anchored:
                return "RETREAT" if dist < 220 else "HOLD"
            return "CHARGE" if ph < 22 else "ADVANCE"
        return "ADVANCE" if arc else "HOLD"
    if tac == "Hammer and Anvil":
        if inf:
            return "SHIELD WALL" if dist < 160 else "HOLD"
        if cav:
            return "HOLD" if t < 24 else "CHARGE"
        return "HOLD"
    if tac == "Chevauchee / Fabian Delay":
        if t < 55 and ratio < 1.5:
            if cav:
                return "FLANK"
            if arc:
                return "ADVANCE" if dist > 190 else "HOLD"
            return "HOLD"
        return "ADVANCE"
    if tac == "Double Envelopment":
        if cav:
            return "FLANK" if t < 40 else "CHARGE"
        if inf:
            return "HOLD" if t < 40 else "ADVANCE"
        return "HOLD" if t < 40 else "ADVANCE"
    if tac == "Wagenburg":
        if inf:
            return "SHIELD WALL" if dist < 200 else "HOLD"
        return "HOLD"
    if tac == "Ambush from Dead Ground":
        if t < 40 and dist > 150:
            return "HOLD"
        return "CHARGE" if not arc else "ADVANCE"
    if tac == "Oblique Order":
        if kind == "Infantry":
            return "ADVANCE"
        if cav:
            return "FLANK"
        return "HOLD"
    if tac == "Pincer Movement":
        if cav or kind == "Infantry":
            return "FLANK" if t < 45 else "CHARGE"
        return "ADVANCE"
    if tac == "False Gap / Lure the Center":
        if kind == "Infantry":
            if 14 <= t < 26 and not anchored:
                return "RETREAT" if dist < 200 else "HOLD"
            return "SHIELD WALL" if t >= 26 and dist < 150 else "ADVANCE"
        if cav:
            return "HOLD" if t < 24 else "FLANK" if t < 50 else "CHARGE"
        return "HOLD" if kind == "Spearmen" and t < 24 else "ADVANCE"
    if tac == "Rolling Flank":
        if cav:
            return "FLANK" if t < 35 else "CHARGE"
        if kind == "Infantry":
            return "ADVANCE" if t < 30 else ("FLANK" if t < 62 else "CHARGE")
        return "ADVANCE" if t > 20 else "HOLD"
    if tac == "Defense in Depth":
        if kind == "Spearmen":
            return "SHIELD WALL" if dist < 180 else "HOLD"
        if kind == "Infantry":
            return "HOLD" if t < 30 else "ADVANCE"
        return "HOLD"
    if tac == "Counter-Charge":
        if (cav or kind == "Infantry") and dist < 110:
            return "CHARGE"
        return "HOLD" if (cav or inf) else "ADVANCE"
    if tac == "Skirmish Screen & Volley":
        if arc:
            return "ADVANCE" if (dist > 200 or dist < 90) else "HOLD"
        return "HOLD" if t < 25 else "ADVANCE"
    if tac == "Night / Dawn Surprise":
        return "CHARGE" if t < 30 and not arc else "ADVANCE"
    if tac == "Crossing the T / Funnel":
        if inf:
            return "SHIELD WALL" if dist < 190 else "HOLD"
        return "HOLD"
    return None

def style_order(b, side, sq, T, ratio, foes, foe_sqs):
    style = b["style"][side]
    kind = sq["kind"]
    t = b["t"] - DEPLOY_TIME
    dist = nearest_foe_dist(sq, foes)
    foe_side = "enemy" if side == "player" else "player"
    inf = kind in ("Infantry", "Spearmen")
    if style == "Counter-Puncher":
        fs = [u for u in foes if u.kind != "Commander"]
        if fs and sum(u.stam for u in fs) / len(fs) < 55 and kind in ("Infantry", "Cavalry"):
            return "CHARGE"
        if inf and dist < 160:
            return "SHIELD WALL"
    elif style == "Flank-Heavy":
        if kind == "Cavalry" and t < 50:
            return "FLANK"
    elif style == "Missile-First":
        us = b["squads"][side].get("Archers")
        broke = us is None or us["routed"] or us["start"] and \
            sum(1 for u in us["units"] if u.alive) < 0.65 * us["start"]
        if inf and t < 30 and not broke:
            return "HOLD"
        if kind == "Archers":
            return "HOLD" if 100 < dist < 250 else "ADVANCE"
    elif style == "Shock & Breakthrough":
        if kind == "Infantry" and ratio > 0.9 and 50 < dist < 280:
            return "CHARGE"
    elif style == "Opportunist":
        if kind == "Cavalry" and any(s["routed"] for s in foe_sqs.values()):
            return "CHARGE"
    elif style == "Headhunter":
        if kind == "Cavalry" and t > 20:
            return "CHARGE"
    elif style == "Attrition & Supply":
        if ratio < 1.3 and inf:
            return "HOLD" if t < 45 else "ADVANCE"
    elif style == "Ambush & Terrain":
        if b["env"]["terrain"] != "plains" and t < 35 and dist > 150:
            return "HOLD"
    elif style == "Disciplined Anchor":
        if inf and dist < 140:
            return "SHIELD WALL"
    return None

def setup_command(b, side, T, style, shares, ratio, hp_m=None, dmg_m=None):
    sc = 0.55 if side == "enemy" else 1.0     # foes get a lighter touch of tactic and style bonuses
    terr = b["env"]["terrain"]
    tac = choose_tactic(T, style, shares, ratio, terr)
    b["tactic"][side] = tac
    b["style"][side] = style
    if hp_m is not None:
        if tac:
            add_mods(hp_m, dmg_m, TACTIC_MOD.get(tac, {}), T, sc)
        add_mods(hp_m, dmg_m, STYLE_MOD.get(style, {}), T, sc)
        tm = style_terrain_mult(style, terr)
        if tm != 1.0:
            for k in dmg_m:
                dmg_m[k] *= 1.0 + (tm - 1.0) * sc
    if tac == "Night / Dawn Surprise":
        b["surprise"][side] = DEPLOY_TIME + 8.0 + 22.0

def post_deploy(b):
    # Style behaviours that need live units: headhunters, anchors, shock troops.
    for side in ("player", "enemy"):
        style = b["style"][side]
        foe = "enemy" if side == "player" else "player"
        fc = b["cmd"][foe]["Commander"]
        for u in b["units"]:
            if u.side != side or u.support:
                continue
            if style == "Headhunter" and (u.rank >= 5 or u.kind == "Cavalry"):
                u.hunt = fc
            if style == "Shock & Breakthrough" and u.rank >= 5 and u.kind in ("Infantry", "Cavalry"):
                u.dmg *= 1.08
        if style == "Disciplined Anchor":
            for sq in b["squads"][side].values():
                sq["disc"] = min(10.0, sq["disc"] + 0.7)

def tactic_line(b, side="player"):
    tac = b["tactic"].get(side)
    return (tac or "no set plan") + " / " + b["style"].get(side, "")

# ---------------- SKILL & DISCIPLINE: soldiers keep learning ----------------

SK_COST = 100.0                                   # linear: same XP for every skill level
DI_COST = [40, 60, 95, 150, 240, 380, 600, 950, 1500]   # exponential: late levels are rare
YARD_SKILL_CAP = 6                                # drilling at home stops here; 7+ needs battles
YARD_DISC_CAP = 5

SKILL_ABILITIES = [
    ("Wild Swing / Loose Shot", "Basic telegraphed attack. No defensive reaction."),
    ("Guard Up", "Raises guard after attacking: -4% damage taken."),
    ("Parry", "Deflects melee strikes (see parry chance)."),
    ("Shield Bash / Shove", "12% chance on a hit to stagger the foe's next swing."),
    ("Riposte", "After a parry, 40% to strike straight back."),
    ("Feint / Target Leading", "+5% to hit weaker foes; archers lead moving targets."),
    ("Bind & Half-Sword", "Thrusts into armor gaps: ignores half of the foe's armor."),
    ("Flowing Counter / Snap Shot", "+5% parry; archers shoot 8% faster."),
    ("Masterstroke", "Parry and strike as one: stronger, likelier ripostes."),
    ("Flawless Execution", "No wasted motion: faster recovery, more crits, heavier staggers."),
]

def eff_skill(s):
    return int(clamp(max(RANKS[s["rank"]][1], s.get("sk", 0)), 1, 10))

def eff_disc(s):
    return int(clamp(max(RANKS[s["rank"]][2], s.get("di", 0)) - (2 if s.get("mloy", 100) < 40 else 0), 1, 10))

def add_skill_xp(s, amt, cap=10):
    lvl = eff_skill(s)
    if lvl >= cap:
        return 0
    s["skxp"] = s.get("skxp", 0.0) + amt
    ups = 0
    while lvl < cap and s["skxp"] >= SK_COST:
        s["skxp"] -= SK_COST
        lvl += 1
        ups += 1
    s["sk"] = lvl
    return ups

def add_disc_xp(s, amt, cap=10):
    lvl = eff_disc(s)
    if lvl >= cap:
        return 0
    s["dixp"] = s.get("dixp", 0.0) + amt
    ups = 0
    while lvl < cap and s["dixp"] >= DI_COST[lvl - 1]:
        s["dixp"] -= DI_COST[lvl - 1]
        lvl += 1
        ups += 1
    s["di"] = lvl
    return ups

def veteran_year():
    # Years of service make soldiers steadily better, even between battles.
    n = 0
    for s in roster:
        if s["inj"] < 70:
            n += add_skill_xp(s, SK_COST * 0.25, cap=6) + add_disc_xp(s, DI_COST[0] * 0.25, cap=5)
    if n and not mute_sim:
        notify("A year of service: %d soldiers gained experience." % n, 4.0)

def skill_progress(s):
    lvl = eff_skill(s)
    return 1.0 if lvl >= 10 else clamp(s.get("skxp", 0.0) / SK_COST, 0, 1)

def disc_progress(s):
    lvl = eff_disc(s)
    return 1.0 if lvl >= 10 else clamp(s.get("dixp", 0.0) / DI_COST[lvl - 1], 0, 1)

def grant_battle_xp(b, victory, rewards):
    n_p = max(1, b["n_units"]["player"])
    shock = b["dead_units"]["player"] / float(n_p)
    outnum = b["n_units"]["enemy"] / float(n_p)
    ups_sk = ups_di = 0
    best = None
    for u in b["units"]:
        if u.side != "player" or u.support:
            continue
        k = u.kills // max(1, len(u.sids))
        hurt = 1.0 - clamp(u.hp / max(1.0, u.maxhp), 0.0, 1.0)
        for sid in u.sids:
            s = by_id(sid)
            if s is None:
                continue
            ups_sk += add_skill_xp(s, 45 + 14 * k + (10 if victory else 0))
            ups_di += add_disc_xp(s, 12 + (8 if victory else 4) + 70 * shock
                                  + 10 * max(0.0, outnum - 1.0) + 25 * hurt
                                  + (15 if b["fallen"]["player"] else 0))
            sk = eff_skill(s)
            if best is None or sk > best[0]:
                best = (sk, s)
    if ups_sk or ups_di:
        rewards.append(f"Veterans learned: {ups_sk} skill and {ups_di} discipline levels gained.")
    if best and best[0] >= 7 and ups_sk:
        rewards.append(f"{best[1]['name']} (Skill {best[0]}): {SKILL_ABILITIES[best[0] - 1][0]}.")

_duty_xp_t = [0.0]

def duty_xp_tick(dt):
    # Drilling and duty teach slowly, but only up to the training-yard caps.
    _duty_xp_t[0] += dt
    if _duty_xp_t[0] < 20.0:
        return
    _duty_xp_t[0] = 0.0
    mult = 1.0 + 0.15 * (blevels["Barracks"] + blevels["Town Garrison"] + blevels["Muster Yard"]) \
        + 0.2 * blevels["Training Grounds"]
    for s in roster:
        if s["inj"] >= 30:
            continue
        d = s["duty"]
        if d == "reserve":
            sk, di = 2.0, 1.5
        elif d.startswith("grd"):
            sk, di = 1.5, 3.0
        elif d.startswith("sec") or d.startswith("esc"):
            sk, di = 4.0, 2.0
        else:
            sk, di = 3.0, 2.0
        add_skill_xp(s, sk * mult, YARD_SKILL_CAP)
        add_disc_xp(s, di * mult, YARD_DISC_CAP)

# -------------------- 5.3: BATTLEFIELD STRUCTURES ---------------------------
# The campaign tile builds the battlefield: your own land shows your real village
# (houses from your Houses, barns from Farms, towers from Watchtowers, walls from
# Walls), enemy land shows its faction's camp, castle or hamlet. Structures matter:
#   houses / walls / towers give cover, barns and towers give archers range,
#   fences and rivers slow troops, bridges become chokepoints, roads speed marches.

CELL = 20
# kind: (w, h, slow, cavslow, cover, range)
STRUCT_FX = {
    "house": (34, 26, 0.8, 0.5, 0.20, 1.0),
    "barn": (54, 36, 0.8, 0.5, 0.18, 1.2),
    "fence": (62, 6, 0.5, 0.4, 0.0, 1.0),
    "wall": (74, 10, 0.35, 0.3, 0.30, 1.0),
    "tower": (22, 22, 0.7, 0.5, 0.30, 1.35),
    "tent": (30, 22, 0.85, 0.6, 0.10, 1.0),
    "hut": (28, 24, 0.8, 0.5, 0.15, 1.0),
    "stakes": (50, 6, 0.55, 0.35, 0.05, 1.0),
    "well": (12, 12, 0.8, 0.6, 0.05, 1.0),
    "totem": (8, 8, 1.0, 1.0, 0.0, 1.0),
    "farm": (84, 54, 0.92, 0.85, 0.0, 1.0),
    "wagon": (46, 14, 0.4, 0.3, 0.35, 1.2),
}

def _mark(grid, x, y, w, h, slow, cav, cover, rng, replace=False):
    for gx in range(int(x // CELL), int((x + w) // CELL) + 1):
        for gy in range(int(y // CELL), int((y + h) // CELL) + 1):
            old = grid.get((gx, gy))
            if old is None or replace:
                grid[(gx, gy)] = (slow, cav, cover, rng)
            else:
                grid[(gx, gy)] = (min(old[0], slow), min(old[1], cav),
                                  max(old[2], cover), max(old[3], rng))

def _add(env, kind, x, y, w=None, h=None):
    fx = STRUCT_FX[kind]
    w = w or fx[0]
    h = h or fx[1]
    env["structs"].append({"kind": kind, "x": x, "y": y, "w": w, "h": h})
    if kind not in ("farm",):
        _mark(env["grid"], x, y, w, h, fx[2], fx[3], fx[4], fx[5])
    else:
        _mark(env["grid"], x, y, w, h, fx[2], fx[3], 0.0, 1.0)

def _village(env, rnd, houses, barns, towers, walls, fences, cx=500, cy=260):
    # central square with a well, houses around it, barns and farms on the edges
    _add(env, "well", cx - 6, cy - 6)
    slots = []
    for ring, rad in ((1, 70), (2, 120)):
        n = 5 if ring == 1 else 8
        for i in range(n):
            a = 6.283 * i / n + rnd.random() * 0.3
            slots.append((cx + math.cos(a) * rad * 1.35, cy + math.sin(a) * rad * 0.8))
    rnd.shuffle(slots)
    for (x, y) in slots[:houses]:
        _add(env, "house", x - 17, y - 13)
    for k in range(barns):
        _add(env, "barn", cx + (-1 if k % 2 == 0 else 1) * rnd.randint(150, 200) - 27,
             cy + rnd.randint(-120, 120))
    for k in range(towers):
        _add(env, "tower", cx + (-1 if k % 2 == 0 else 1) * rnd.randint(95, 170) - 11,
             cy + (-1 if (k // 2) % 2 == 0 else 1) * rnd.randint(70, 150))
    for k in range(walls):
        _add(env, "wall", cx - 37 + rnd.randint(-120, 120), 78 if k % 2 == 0 else BASE_H - 90)
    for k in range(fences):
        horiz = rnd.random() < 0.5
        x = cx + rnd.randint(-210, 190)
        y = cy + rnd.randint(-150, 140)
        _add(env, "fence", x, y, 62 if horiz else 6, 6 if horiz else 62)

def _settle_structs(env, rnd, stl):
    n0 = len(env["structs"])
    _settle_structs0(env, rnd, stl)
    for s in env["structs"][n0:]:
        s["stl"] = stl["level"]
        s["styp"] = stl["type"]

def _settle_structs0(env, rnd, stl):
    lv, typ = stl["level"], stl["type"]
    if typ == "Watch Post":
        for k in range(lv + 1):
            _add(env, "tower", 340 + rnd.randint(-30, 30), int(BASE_H * (k + 1) / (lv + 2)) - 11)
    elif typ == "Fort":
        gx = 380
        for y0 in range(50, BASE_H - 50, 70):
            if 200 < y0 < 300:
                continue                                   # the gate
            _add(env, "wall", gx, y0, 12, 70)
        env["gates"] = [(gx, 260, 330)]
        _add(env, "tower", gx - 5, 190)
        _add(env, "tower", gx - 5, 300)
        if lv >= 2:
            _add(env, "tower", gx - 5, 60)
            _add(env, "tower", gx - 5, BASE_H - 80)
        if lv >= 3:
            for k in range(4):
                _add(env, "stakes", gx + 40, 70 + k * 110, 6, 50)
    elif typ == "Village":
        for k in range(2 * lv):
            _add(env, "house", 300 + rnd.randint(0, 170), 70 + rnd.randint(0, BASE_H - 150))
        if lv >= 2:
            _add(env, "barn", 330 + rnd.randint(0, 80), 110 + rnd.randint(0, 260))
    elif typ == "Supply Depot":
        for k in range(1 + lv):
            _add(env, "barn", 300 + (k % 2) * 90, 90 + k * 95)
        _add(env, "fence", 300, 70, 62, 6)
        _add(env, "well", 400, 250)

def build_field0(env, tx, ty, tile):
    # Fill env["structs"] and env["grid"] from the campaign tile. Same tile = same field.
    rnd = random.Random(tx * 7919 + ty * 104729 + 17)
    env["structs"] = []
    env["grid"] = {}
    env["roads"] = []
    env["rivers"] = []
    kind = "village"
    owner = territories[ty][tx]["owner"]
    faction = tile.get("faction", "Kingdom") if owner != 1 else "Realm"
    if owner == 1:
        h = blevels["House"]
        _village(env, rnd, int(clamp(3 + h, 3, 12)), int(clamp(blevels["Farm"] // 2, 1, 3)),
                 int(clamp(blevels["Watchtower"], 0, 3)), int(clamp(blevels["Walls"], 0, 3)), 3)
        env["roads"].append((0, 250, WORLD_W, 34))
        env["kind"] = "your village"
        stl = territories[ty][tx].get("settle")
        if stl:
            _settle_structs(env, rnd, stl)
            env["kind"] = "your village + " + stl["type"].lower()
    elif faction == "Bandits":
        for k in range(4):
            _add(env, "tent", 560 + rnd.randint(-40, 140), 120 + k * 80 + rnd.randint(-15, 15))
        for k in range(4):
            _add(env, "stakes", 520 + rnd.randint(-30, 40), 90 + k * 95, 6, 50)
        env["kind"] = "bandit camp"
    elif faction == "Tribes":
        for k in range(4):
            _add(env, "hut", 560 + rnd.randint(-40, 130), 110 + k * 85 + rnd.randint(-12, 12))
        _add(env, "totem", 640, 250)
        _add(env, "totem", 600, 150)
        env["kind"] = "tribal camp"
    elif faction == "Free Folk" or tile.get("strength", 0) < 22:
        _village(env, rnd, 6, 1, 0, 0, 4, cx=540)
        env["roads"].append((0, 250, WORLD_W, 30))
        env["kind"] = "hamlet"
    else:
        # castle siege: a wall line with a gate gap and flanking towers
        gx = 690
        gap_top, gap_bot = 225, 295
        for y0 in range(70, gap_top - 60, 70):
            _add(env, "wall", gx, y0, 12, 70)
        _add(env, "wall", gx, gap_top - 70, 12, 70)
        _add(env, "wall", gx, gap_bot, 12, 70)
        env["gates"] = [(gx, gap_top, gap_bot)]
        for y0 in range(gap_bot + 70, BASE_H - 60, 70):
            _add(env, "wall", gx, y0, 12, 70)
        _add(env, "tower", gx - 6, gap_top - 30)
        _add(env, "tower", gx - 6, gap_bot + 8)
        _add(env, "tower", gx - 6, 62)
        _add(env, "tower", gx - 6, BASE_H - 84)
        env["kind"] = "castle"
    # a river crossing now and then: a slow ford with a bridge chokepoint
    if env["kind"] in ("hamlet", "your village") and rnd.random() < 0.3 or \
            env["terrain"] == "marsh" and rnd.random() < 0.5:
        rx = rnd.randint(430, 570)
        env["rivers"].append((rx, 0, 46, BASE_H))
        _mark(env["grid"], rx, 0, 46, BASE_H, 0.4, 0.3, 0.0, 1.0, True)
        by = rnd.randint(150, 330)
        env["bridge"] = (rx - 4, by, 54, 34)
        _mark(env["grid"], rx - 4, by, 54, 34, 1.0, 1.0, 0.0, 1.0, True)
        env["kind"] += " + river crossing"
    for (px, py, pw, ph) in env["roads"]:
        for gx in range(int(px // CELL), int((px + pw) // CELL) + 1):
            for gy in range(int(py // CELL), int((py + ph) // CELL) + 1):
                if (gx, gy) not in env["grid"]:
                    env["grid"][(gx, gy)] = (1.12, 1.12, 0.0, 1.0)
    # trees slow cavalry and give some cover
    for (x, y, r, _v) in env["trees"]:
        c = env["grid"].get((int(x // CELL), int(y // CELL)))
        if c is None:
            env["grid"][(int(x // CELL), int(y // CELL))] = (0.85, 0.6, 0.12, 1.0)
    return env["kind"]

def cell_at(b, u):
    return b["grid"].get((int(u.x) // CELL, int(u.y) // CELL))

def build_field(env, tx, ty, tile):
    # The old 1000x520 layouts sit in the middle of the bigger field; the margins are open ground for flanking.
    trees = env.get("trees", [])
    env["trees"] = []
    kind = build_field0(env, tx, ty, tile)
    for s_ in env["structs"]:
        s_["x"] += FOX
        s_["y"] += FOY
    env["roads"] = [(0, py + FOY, WORLD_W, ph) for (px, py, pw, ph) in env["roads"]]
    env["rivers"] = [(rx + FOX, 0, rw, WORLD_H) for (rx, ry, rw, rh) in env["rivers"]]
    if env.get("bridge"):
        bx, by, bw, bh = env["bridge"]
        env["bridge"] = (bx + FOX, by + FOY, bw, bh)
    if env.get("gates"):
        env["gates"] = [(gx + FOX, a + FOY, c + FOY) for (gx, a, c) in env["gates"]]
    env["grid"] = {(gx + FOX // CELL, gy + FOY // CELL): v for (gx, gy), v in env["grid"].items()}
    for (rx, ry, rw, rh) in env["rivers"]:
        _mark(env["grid"], rx, 0, rw, WORLD_H, 0.4, 0.3, 0.0, 1.0, True)
    if env.get("bridge"):
        bx, by, bw, bh = env["bridge"]
        _mark(env["grid"], bx, by, bw, bh, 1.0, 1.0, 0.0, 1.0, True)
    env["trees"] = trees
    for (x, y, r, _v) in trees:
        c = env["grid"].get((int(x // CELL), int(y // CELL)))
        if c is None:
            env["grid"][(int(x // CELL), int(y // CELL))] = (0.85, 0.6, 0.12, 1.0)
    return kind

# -------------------- 0.5.5: BATTLE LAYOUTS, WEATHER, EFFECTS, BACKUP ---------------------

# ---- settings helpers (how long the battlefield remembers) ----
FADE_OPTS = [30, 90, 180, 360, 900, 0]            # 0 = stays for the whole battle
WEATHER_OPTS = ["Auto", "Clear", "Rain", "Fog", "Snow", "Storm"]
EFFECT_OPTS = ["FULL", "BASIC", "OFF"]
OVERLAY_OPTS = ["DEPLOY", "ALWAYS", "OFF"]
WEATHERS = ["Clear", "Rain", "Fog", "Snow", "Storm"]

def fade_label(v):
    if v == 0:
        return "NEVER"
    return f"{v} sec" if v < 120 else f"{v // 60} min"

def fade_for(key):
    v = settings.get(key, 0)
    return 1e9 if v == 0 else float(v)

def cycle_opt(opts, cur):
    return opts[(opts.index(cur) + 1) % len(opts)] if cur in opts else opts[0]

WEATHER_INFO = {
    "Clear": "Dry ground. No penalties.",
    "Rain": "The ground slowly turns to mud: everyone slows (horses most), charges hit softer, arrows fly shorter.",
    "Fog": "Archers lose a third of their range. Cavalry and charging troops are unaffected.",
    "Snow": "A cold, slow field: all troops move a little slower, horses more. Footprints show clearly.",
    "Storm": "Heavy rain and wind: fast mud, short and scattered arrows, thunder shakes nerves.",
}

def pick_weather(terrain):
    s = settings.get("weather", "Auto")
    if s in WEATHERS:
        return s
    w = {"Clear": 52, "Rain": 22, "Fog": 10, "Snow": 6, "Storm": 10}
    if terrain == "marsh":
        w["Rain"] += 14
        w["Fog"] += 14
    elif terrain == "hills":
        w["Snow"] += 8
        w["Fog"] += 6
    elif terrain == "forest":
        w["Rain"] += 6
    tot = sum(w.values())
    r = random.uniform(0, tot)
    for k in WEATHERS:
        r -= w[k]
        if r <= 0:
            return k
    return "Clear"

def setup_weather(b):
    wx = pick_weather(b["env"]["terrain"])
    b["weather"] = wx
    base = {"Rain": 0.22, "Storm": 0.35, "Snow": 0.12}.get(wx, 0.0)
    if b["env"]["terrain"] == "marsh":
        base += 0.2
    b["mud"] = clamp(base, 0.0, 1.0)
    b["puddles"] = []
    b["wx_flash"] = 0.0
    b["wx_thunder"] = random.uniform(6.0, 14.0)
    b["wx_rain_t"] = 0.0
    if wx != "Clear" and not b.get("headless"):
        b["log"].append((0.0, "Weather: " + wx + ". " + WEATHER_INFO[wx].split(".")[0] + "."))
    if wx in ("Rain", "Storm"):
        for _ in range(int(6 + 10 * b["mud"])):
            b["puddles"].append((random.uniform(60, WORLD_W - 60), random.uniform(50, WORLD_H - 50),
                                 random.uniform(10, 26)))

def update_weather(b, dt):
    wx = b.get("weather", "Clear")
    if wx == "Clear":
        b["mud"] = max(0.0, b.get("mud", 0.0) - 0.0015 * dt)
        return
    m = b["mud"]
    if wx == "Rain":
        m = min(0.8, m + 0.0045 * dt)
    elif wx == "Storm":
        m = min(1.0, m + 0.009 * dt)
    elif wx == "Snow":
        m = min(0.3, m + 0.0015 * dt)
    b["mud"] = m
    if wx in ("Rain", "Storm") and len(b["puddles"]) < 36 and random.random() < dt * (0.4 if wx == "Rain" else 0.9):
        b["puddles"].append((random.uniform(60, WORLD_W - 60), random.uniform(50, WORLD_H - 50),
                             random.uniform(10, 28)))
    if wx == "Storm":
        b["wx_flash"] = max(0.0, b["wx_flash"] - dt)
        b["wx_thunder"] -= dt
        if b["wx_thunder"] <= 0:
            b["wx_thunder"] = random.uniform(9.0, 20.0)
            b["wx_flash"] = 0.3
            if not b.get("headless") and not mute_sim:
                play_sound("thunder", 0.6)
    if wx in ("Rain", "Storm") and not b.get("headless") and not mute_sim:
        b["wx_rain_t"] -= dt
        if b["wx_rain_t"] <= 0:
            b["wx_rain_t"] = 2.2
            play_sound("rain", 0.16 if wx == "Rain" else 0.26)

def wx_speed(b, u):
    m = b.get("mud", 0.0)
    f = 1.0 - m * (0.30 + (0.20 if u.kind == "Cavalry" else 0.0))
    if b.get("weather") == "Snow":
        f *= 0.88 if u.kind == "Cavalry" else 0.93
    return max(0.45, f)

def wx_range(b):
    return {"Rain": 0.92, "Fog": 0.68, "Snow": 0.95, "Storm": 0.78}.get(b.get("weather"), 1.0)

def wx_charge(b):
    return 1.0 - 0.45 * b.get("mud", 0.0)

# ---- combat effects: parry rings, block flashes, slashes, falls ----
FX_LIFE = {"parry": 0.4, "block": 0.32, "slash": 0.22, "fall": 0.7, "stick": 2.5, "chip": 0.45,
           "blood": 0.45, "ring": 0.5, "spray": 0.4}

def fx_on(b, level="BASIC"):
    if mute_sim or b.get("headless"):
        return False
    e = settings.get("effects", "FULL")
    if e == "OFF":
        return False
    if level == "FULL" and (e != "FULL" or settings["graphics"] == "LOW"):
        return False
    return True

def spawn_ev(b, x, y, kind, vx=0.0, vy=0.0, size=1.0, col=None):
    fx = b["fx"]
    cap = FX_CAP.get(settings["graphics"], 140) + 120
    if len(fx) >= cap:
        del fx[:30]
    fx.append([x, y, vx, vy, 0.0, FX_LIFE.get(kind, 0.4), kind, size, col])

def fx_parry(b, tg, at):
    if not fx_on(b, "FULL"):
        return
    mx, my = (tg.x + at.x) / 2.0, (tg.y + at.y) / 2.0 - 3
    spawn_ev(b, mx, my, "parry", size=1.0)
    for _ in range(3):
        a = random.uniform(0, 6.28)
        spawn_ev(b, mx, my, "chip", math.cos(a) * 40, math.sin(a) * 40 - 10, 1.0, (255, 235, 150))
    b["sfx"].append("parry")

def fx_block(b, tg, at=None):
    if not fx_on(b, "FULL"):
        return
    fc = 1 if tg.side == "player" else -1
    sx = tg.x + tg.face * 7
    spawn_ev(b, sx, tg.y - 3, "block", size=0.8)
    for _ in range(2):
        spawn_ev(b, sx, tg.y - 3, "chip", random.uniform(-30, 30), random.uniform(-35, 5), 1.0, (150, 110, 70))
    if at is not None:
        n = math.hypot(tg.x - at.x, tg.y - at.y) or 1.0
        spawn_ev(b, sx, tg.y - 3, "stick", (tg.x - at.x) / n, (tg.y - at.y) / n, 1.0)
    b["sfx"].append("block")

def fx_slash(b, tg, at, crit):
    if not fx_on(b, "FULL"):
        return
    dx, dy = tg.x - at.x, tg.y - at.y
    n = math.hypot(dx, dy) or 1.0
    spawn_ev(b, tg.x, tg.y - 3, "slash", dx / n, dy / n, 1.6 if crit else 1.0, (255, 80, 60) if crit else (240, 240, 230))
    for _ in range(3 if crit else 1):
        spawn_ev(b, tg.x, tg.y - 4, "blood", dx / n * 40 + random.uniform(-25, 25),
                 dy / n * 40 + random.uniform(-30, 5), 1.0, (150, 24, 22))
    if crit:
        b["sfx"].append("crit")

def fx_fall(b, u):
    if not fx_on(b, "FULL"):
        return
    spawn_ev(b, u.x, u.y, "fall", 0.0, 0.0, UNIT_STATS[u.kind]["r"] if u.kind in UNIT_STATS else 6,
             (95, 105, 135) if u.side == "player" else (140, 90, 80))

# ---- cavalry safety ----
def cavalry_safety(b, side, sq, foes, ratio, T):
    # Horse that stands about gets run down. Near the enemy they charge, flank round spears, or ride clear.
    cx, cy = squad_center(sq)
    if cx is None:
        return None
    near = [f for f in foes if (f.x - cx) ** 2 + (f.y - cy) ** 2 < 230.0 ** 2]
    if not near:
        return None
    alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
    frac = len(alive) / float(max(1, sq["start"]))
    spears = sum(1 for f in near if f.kind == "Spearmen") / float(len(near))
    if frac < 0.4 and len(near) > 2 * len(alive) and T >= 3:
        return "RETREAT"
    if sq["order"] in ("HOLD", "SHIELD WALL") or sq["order"] == "ADVANCE":
        if spears >= 0.5:
            return "FLANK" if T >= 5 else "ADVANCE"
        return "CHARGE"
    if sq["order"] == "CHARGE" and spears >= 0.6 and T >= 4:
        return "FLANK"
    return None

def gate_steer(u, vx, vy, gates):
    for (gx, y0, y1) in gates:
        dxg = gx + 6 - u.x
        if abs(dxg) < 130 and dxg * vx > 0 and not (y0 + 8 < u.y < y1 - 8):
            ty = (y0 + y1) / 2.0
            vy += clamp((ty - u.y) / 60.0, -1.0, 1.0) * 1.3
            n = math.hypot(vx, vy) or 1.0
            return vx / n, vy / n
    return vx, vy

# ---- formation layouts: every historical tactic has a shape you can see ----
HIST = {
    "Feigned Retreat": "Hastings 1066: a thin line seems ready to break while the horse wait out on the wings.",
    "Hammer and Anvil": "Gaugamela: foot pin the enemy in the centre, a mass of cavalry waits on one flank.",
    "Chevauchee / Fabian Delay": "Fabius vs Hannibal: a loose, spread-out order that refuses the big fight.",
    "Double Envelopment": "Cannae 216 BC: the centre bows forward, both wings of horse close the ring.",
    "Wagenburg": "Hussite war wagons: a wall of wagons with archers and spears inside.",
    "Ambush from Dead Ground": "Teutoburg 9 AD: everyone packed tight on one flank, hidden, then they burst out.",
    "Oblique Order": "Leuctra 371 BC: one strong wing steps forward, the other wing is held back.",
    "Pincer Movement": "Zulu horns: the centre falls back while two horns reach forward to squeeze.",
    "False Gap / Lure the Center": "A hole left in the centre draws them in; horse and bows wait behind it.",
    "Rolling Flank": "Mongol style: groups of horse sweep round the flank one after another.",
    "Defense in Depth": "Roman triple line: spears, then foot, then bows, with reserves far behind.",
    "Counter-Charge": "Heavy horse massed behind the line, wedge-shaped, to answer their charge.",
    "Skirmish Screen & Volley": "A thin screen of archers forward, the main line behind them.",
    "Night / Dawn Surprise": "Dense assault columns that strike before the enemy has formed up.",
    "Crossing the T / Funnel": "Archers curve into a crescent so every volley converges on one point.",
}

def g_rect(n, back0, lat_c, width, sx=18.0, sy=20.0):
    sx *= 1.3
    sy *= 1.3
    width *= 1.3
    per = max(1, int(width // sy) + 1)
    out = []
    for i in range(n):
        r, c = divmod(i, per)
        m = min(per, n - r * per)
        out.append((back0 + r * sx, lat_c + (c - (m - 1) / 2.0) * sy))
    return out

def g_line(n, back, lat0, lat1, rows_gap=16.0):
    per = max(1, int(abs(lat1 - lat0) // 15) + 1)
    out = []
    for i in range(n):
        r, c = divmod(i, per)
        m = min(per, n - r * per)
        f = 0.5 if m == 1 else c / (m - 1.0)
        out.append((back + r * rows_gap, lat0 + (lat1 - lat0) * f))
    return out

def g_arc(n, back, lat_c, rad, a_max, bow, rows_gap=16.0):
    per = max(1, int(rad * 2 * a_max // 15) + 1)
    out = []
    for i in range(n):
        r, c = divmod(i, per)
        m = min(per, n - r * per)
        f = 0.5 if m == 1 else c / (m - 1.0)
        a = -a_max + 2 * a_max * f
        out.append((back + bow * rad * (1 - math.cos(a)) + r * rows_gap, lat_c + rad * math.sin(a)))
    return out

def g_wedge(n, apex, lat_c, sp=17.0):
    out, k = [], 0
    while len(out) < n:
        for j in range(2 * k + 1):
            out.append((apex + k * sp * 0.9, lat_c + (j - k) * sp))
        k += 1
    return out[:n]

def g_diag(n, b0, l0, b1, l1, rows_gap=16.0):
    span = math.hypot(b1 - b0, l1 - l0)
    per = max(1, int(span // 15) + 1)
    out = []
    for i in range(n):
        r, c = divmod(i, per)
        m = min(per, n - r * per)
        f = 0.5 if m == 1 else c / (m - 1.0)
        out.append((b0 + (b1 - b0) * f + r * rows_gap, l0 + (l1 - l0) * f))
    return out

def _split3(pts, n):
    k = max(1, (n + 2) // 3)
    return [pts[i:i + k] for i in range(0, n, k)]

def layout_points(b, side, name, cnt):
    # Returns {kind: [(back, lat), ...]} or None. back>0 is behind the front line, lat is sideways.
    ni, ns, na, nc = cnt["Infantry"], cnt["Spearmen"], cnt["Archers"], cnt["Cavalry"]
    nm = ni + ns
    tx, ty = b["target"]
    sg = 1 if (tx + ty + (1 if side == "enemy" else 0)) % 2 else -1
    R = {}
    mel = None
    mode = "ends"
    cav = []
    arc = []
    if name == "Feigned Retreat":
        mel = g_rect(nm, 0, 0, 400, 16, 22)
        arc = g_rect(na, 72, 0, 200)
        cav = g_rect(nc // 2, 120, -215, 50) + g_rect(nc - nc // 2, 120, 215, 50)
    elif name == "Hammer and Anvil":
        mel = g_rect(nm, 0, 0, 360, 17, 20)
        arc = g_rect(na, 64, 0, 240)
        cav = g_rect(nc, 30, sg * 215, 80, 16, 18)
    elif name == "Chevauchee / Fabian Delay":
        mel = g_rect(nm, 0, 0, 440, 30, 36)
        arc = g_rect(na, 95, 0, 320, 28, 34)
        cav = g_rect(nc, 150, 0, 120, 26, 30)
    elif name == "Double Envelopment":
        mel = g_arc(nm, 0, 0, 290, 0.75, 1.0)
        arc = g_rect(na, 100, 0, 200)
        cav = g_rect(nc // 2, 50, -235, 40) + g_rect(nc - nc // 2, 50, 235, 40)
    elif name == "Wagenburg":
        mel = g_rect(nm, 12, 0, 280, 17, 20)
        arc = g_rect(na, 78, 0, 230)
        cav = g_rect(nc, 140, 0, 150)
    elif name == "Ambush from Dead Ground":
        mel = g_rect(nm, 40, sg * 190, 110, 16, 18)
        arc = g_rect(na, 120, sg * 190, 100, 16, 18)
        cav = g_rect(nc, 170, sg * 190, 90, 16, 18)
    elif name == "Oblique Order":
        mel = g_diag(nm, 105, -sg * 215, -30, sg * 215, 15)
        arc = g_rect(na, 150, -sg * 180, 110)
        cav = g_rect(nc, 40, sg * 195, 90, 16, 18)
    elif name == "Pincer Movement":
        mel = g_arc(nm, 10, 0, 300, 0.7, -1.0)
        arc = g_rect(na, 55, 0, 170)
        cav = g_rect(nc // 2, -100, -218, 40) + g_rect(nc - nc // 2, -100, 218, 40)
        cav = [(c[0], c[1]) for c in cav]
    elif name == "False Gap / Lure the Center":
        half = (nm + 1) // 2
        left = g_rect(half, 0, -150, 190)
        right = g_rect(nm - half, 0, 150, 190)
        mel = []
        for i in range(nm):
            mel.append(left.pop(0) if (i % 2 == 0 and left) or not right else right.pop(0))
        arc = g_rect(na // 2, 66, -150, 130) + g_rect(na - na // 2, 66, 150, 130)
        cav = g_rect(nc, 48, 0, 70, 16, 18)
    elif name == "Rolling Flank":
        mel = g_rect(nm, 0, 0, 380)
        arc = g_rect(na, 64, 0, 200)
        parts = _split3(list(range(nc)), nc)
        for gi, ids in enumerate(parts):
            cav += g_rect(len(ids), 10 + gi * 56, sg * 220, 40, 14, 18)
    elif name == "Defense in Depth":
        mode = "spears_front"
        mel = g_rect(ns, 0, 0, 400, 16, 22) + g_rect(ni, 70, 0, 340, 16, 22)
        arc = g_rect(na, 142, 0, 260)
        cav = g_rect(nc, 215, 0, 130)
    elif name == "Counter-Charge":
        mel = g_rect(nm, 0, 0, 380, 16, 21)
        cav = g_wedge(nc, 44, 0)
        arc = g_rect(na, 110, 0, 260)
    elif name == "Skirmish Screen & Volley":
        arc = g_line(na, -48, -200, 200, 14)
        mel = g_rect(nm, 64, 0, 360)
        cav = g_rect(nc // 2, 100, -235, 50) + g_rect(nc - nc // 2, 100, 235, 50)
    elif name == "Night / Dawn Surprise":
        third = _split3(list(range(nm)), nm)
        mel = []
        for gi, ids in enumerate(third):
            mel += g_rect(len(ids), -28, (gi - 1) * 150, 70, 16, 18)
        arc = g_rect(na // 2, 40, -75, 70) + g_rect(na - na // 2, 40, 75, 70)
        cav = g_rect(nc // 2, 0, -225, 50) + g_rect(nc - nc // 2, 0, 225, 50)
    elif name == "Crossing the T / Funnel":
        arc = g_arc(na, 6, 0, 270, 1.0, -1.0, 15)
        mel = g_rect(nm, 8, 0, 130)
        cav = g_rect(nc, 90, 0, 110)
    else:
        return None
    # melee assignment
    if mel is None:
        mel = []
    mel = mel[:nm]
    while len(mel) < nm:
        mel.append((20, 0))
    if mode == "spears_front":
        R["Spearmen"] = mel[:ns]
        R["Infantry"] = mel[ns:]
    else:
        order = sorted(range(nm), key=lambda i: -abs(mel[i][1]))      # spears take the outer ends
        sp_idx = set(order[:ns])
        R["Spearmen"] = [mel[i] for i in range(nm) if i in sp_idx]
        R["Infantry"] = [mel[i] for i in range(nm) if i not in sp_idx]
        R["Spearmen"].sort(key=lambda p: p[0])
        R["Infantry"].sort(key=lambda p: p[0])
    R["Archers"] = arc[:na] + [(100, 0)] * max(0, na - len(arc))
    R["Cavalry"] = [(bk, lat * 1.5) for (bk, lat) in (cav[:nc] + [(150, 0)] * max(0, nc - len(cav)))]
    return R

def wagon_ring(b, side, rot=True):
    d, fx, mid = _frame_of(side)
    env = b["env"]
    ws = []
    for lat in range(-168, 169, 56):
        ws.append((fx + d * 30, mid + lat, 14, 46))
    for bk in (20, 76, 132):
        for sgn in (-1, 1):
            ws.append((fx - d * bk, mid + sgn * 188, 46, 14))
    for (cx, cy, w, h) in ws:
        _add(env, "wagon", cx - w / 2.0, cy - h / 2.0, w, h)
        env["structs"][-1]["side"] = side

def _frame_of(side):
    d = 1 if side == "player" else -1
    return d, (340.0 + FOX - START_PUSH if side == "player" else WORLD_W - 340.0 - FOX + START_PUSH), WORLD_H / 2.0

def layout_battle(b):
    b["layout"] = {"player": None, "enemy": None}
    if not F.get("layout", True):
        return
    for side in ("player", "enemy"):
        name = b["tactic"].get(side)
        if not name:
            continue
        us = {k: sorted([u for u in b["units"] if u.side == side and u.kind == k and not u.support],
                        key=lambda u: (u.sq["idx"] if u.sq else 1))
              for k in UNIT_ORDER}
        cnt = {k: len(v) for k, v in us.items()}
        if sum(cnt.values()) < 6:
            continue
        pts = layout_points(b, side, name, cnt)
        if pts is None:
            continue
        d, fx, mid = _frame_of(side)
        keep = b.get("settle") and side == "player"
        for k in UNIT_ORDER:
            for u, (bk, lat) in zip(us[k], pts[k]):
                if keep:
                    bk = max(bk, 6.0)
                hx = clamp(fx - d * bk, 24, WORLD_W - 24)
                hy = clamp(mid + lat, 34, WORLD_H - 34)
                u.home = (hx, hy)
                u.x = hx - d * 170.0
                u.y = hy
                u.hold = None
                u.flank = mid - FLANK_DY if hy < mid else mid + FLANK_DY
        for k, sq in b["squads"][side].items():
            alive = [u for u in sq["units"] if not u.support]
            if not alive:
                continue
            ax = sum(u.home[0] for u in alive) / len(alive)
            ay = sum(u.home[1] for u in alive) / len(alive)
            sq["ax"], sq["ay"], sq["ax0"] = ax, ay, ax
            for u in alive:
                u.off = (u.home[0] - ax, u.home[1] - ay)
        b["layout"][side] = name
        if name == "Wagenburg":
            wagon_ring(b, side)
    if b["layout"]["player"]:
        b["log"].append((0.0, "Formation: " + b["layout"]["player"]))

def convoy_escort_layout(b):
    # Ambush scenarios: the convoy's wagons stand on the field and the escort rings them.
    scn = b.get("scn")
    if not scn or scn.get("kind") != "ambush":
        return
    d, fx, mid = _frame_of("player")
    cx = fx - d * 40.0
    env = b["env"]
    for i in range(5):
        lat = (i - 2) * 34
        _add(env, "wagon", cx - 8, mid + lat - 15, 16, 30)
        env["structs"][-1]["side"] = "player"
        env["structs"][-1]["convoy"] = True
    b["convoy_pos"] = (cx, mid)
    by = {k: [u for u in b["units"] if u.side == "player" and u.kind == k and not u.support] for k in UNIT_ORDER}
    def ring(us, rad, a0, a1):
        n = max(1, len(us))
        for i, u in enumerate(us):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            hx = clamp(cx + d * rad * math.cos(a), 24, WORLD_W - 24)
            hy = clamp(mid + rad * 1.3 * math.sin(a), 34, WORLD_H - 34)
            u.home = (hx, hy)
            u.x, u.y = hx - d * 120.0, hy
            u.hold = None
            u.flank = mid - FLANK_DY if hy < mid else mid + FLANK_DY
    ring(by["Archers"], 38, -1.2, 1.2)                # inside, shooting over the wagons
    ring(by["Spearmen"], 78, -1.45, 1.45)
    ring(by["Infantry"], 100, -1.55, 1.55)
    ring(by["Cavalry"], 135, -1.0, 1.0)
    for k, sq in b["squads"]["player"].items():
        alive = [u for u in sq["units"] if not u.support]
        if not alive:
            continue
        ax = sum(u.home[0] for u in alive) / len(alive)
        ay = sum(u.home[1] for u in alive) / len(alive)
        sq["ax"], sq["ay"], sq["ax0"] = ax, ay, ax
        for u in alive:
            u.off = (u.home[0] - ax, u.home[1] - ay)
    b["log"].append((0.0, "The escort rings the convoy wagons."))

def update_settle_heal(b, dt):
    sb = b.get("settle")
    if not sb or sb["type"] not in ("Village", "Supply Depot"):
        return
    b["sh_t2"] = b.get("sh_t2", 0.0) + dt
    if b["sh_t2"] < 0.5:
        return
    k, b["sh_t2"] = b["sh_t2"], 0.0
    pts = [(s["x"] + s["w"] / 2.0, s["y"] + s["h"] / 2.0) for s in b["env"]["structs"] if s.get("stl")]
    if not pts:
        return
    rate = 0.8 * sb["level"] * k
    for u in b["units"]:
        if u.side == "player" and u.alive and not u.support and u.hp < u.maxhp:
            for (px, py) in pts:
                if (u.x - px) ** 2 + (u.y - py) ** 2 < 150.0 ** 2:
                    u.hp = min(u.maxhp, u.hp + rate * (1.0 + u.maxhp / 100.0))
                    break

# ---- legion backup in battle ----
def backup_pending_count(b):
    return sum(len(p["ids"]) for p in b.get("backup", []))

def check_backup(b, dt):
    if b.get("no_backup"):
        return
    if b["over"] or b.get("headless") and not F.get("bk_headless", True):
        return
    b["bk_t"] = b.get("bk_t", 4.0) - dt
    if b["bk_t"] > 0:
        return
    b["bk_t"] = 3.0
    # Half the army dead or broken: the commander calls for help whatever the odds look like.
    tot = max(1, b["n_units"]["player"])
    routed_n = sum(1 for u in b["units"] if u.side == "player" and not u.support and u.alive and u.state == "rout")
    half = (sum(b["dead"]["player"].values()) + routed_n) >= 0.5 * tot
    if b["t"] < DEPLOY_TIME + 12 or b.get("bk_calls", 0) >= (5 if half else 3) or b["fallen"]["player"] and not b["repl_done"]["player"]:
        return
    if b.get("backup") and any(p["left"] > 0 for p in b["backup"]):
        return
    if b["t"] - b.get("bk_last", -99.0) < (12.0 if half else 25.0):
        return
    mine, theirs = active_hp(b, "player"), max(1.0, active_hp(b, "enemy"))
    weak = [sq for sq in b["squads"]["player"].values() if not sq["routed"]
            and sum(1 for u in sq["units"] if u.alive) < 0.5 * sq["start"]]
    ratio = mine / theirs
    if ratio >= 0.78 and not (weak and ratio < 1.0) and not half:
        return
    req = "half the army cannot fight" if half else ("outnumbered" if ratio < 0.78 else "a squad is breaking")
    # The ping points at the squad that needs help most.
    need = min(weak, key=lambda s: sum(1 for u in s["units"] if u.alive) / max(1.0, s["start"])) if weak else None
    if need is None:
        need = min(b["squads"]["player"].values(), key=lambda s: sum(u.hp for u in s["units"] if u.alive) / max(1.0, s["start"]), default=None)
    if need is not None:
        cx, cy = squad_center(need)
        if cx is not None:
            b["bk_need"] = (cx, cy, need.get("num", 0), need["kind"])
    b["bk_req"] = (b["t"], req)
    got = dispatch_backup(b, req)
    if not got:
        b["bk_last"] = b["t"] - 12.0

def dispatch_backup(b, req, max_dist=None):
    tx, ty = b["target"]
    scn = b.get("scn")
    busy = busy_ids()
    inb = set()
    for u in b["units"]:
        if u.side == "player":
            inb.update(u.sids)
    q_sent = qrf_dispatch(b, req)
    cands = []
    for L in legions:
        if scn and scn.get("legion") == L["id"]:
            continue
        if L["mission"] not in (AUTO, "Defend Territory", "Escort / Reinforce"):
            continue
        if L["mission"] == AUTO and not L.get("ready"):
            continue
        if any(p["legion"] == L["id"] for p in b.get("backup", [])):
            continue
        ids = [i for i in legion_unit_ids(L) if i not in busy and i not in inb]
        if len(ids) < 3:
            continue
        dist = abs(L["pos"][0] - tx) + abs(L["pos"][1] - ty)
        if max_dist is not None and dist > max_dist:
            continue
        eta = clamp(6.0 + 2.5 * dist, 6.0, 30.0)
        cands.append((eta, L, ids))
    if not cands:
        if q_sent:
            b["bk_calls"] = b.get("bk_calls", 0) + 1
            b["bk_last"] = b["t"]
        return q_sent
    cands.sort(key=lambda c: c[0])
    sent = 0
    for eta, L, ids in cands[:2]:
        ids = ids[:90]
        b.setdefault("backup", []).append({"legion": L["id"], "name": L["name"], "ids": ids,
                                           "left": eta, "eta": eta, "arrived": False})
        b.setdefault("backup_ids", set()).update(ids)
        L["pos"] = [tx, ty]
        L["status"] = "Reinforcing " + b["name"]
        L["done"] = L.get("done", 0) + 1
        nd = b.get("bk_need")
        where = f" to help squad {nd[2]} ({nd[3].lower()})" if nd else ""
        b["log"].append((b["t"], f"BACKUP requested ({req}): {L['name']} ({len(ids)} and its commander) marches{where}, ETA {int(eta)}s"))
        b["join_banner"] = (f"PING: {L['name']} responds{where}", b["t"])
        del b["log"][:-6]
        sent += 1
    if sent or q_sent:
        b["bk_calls"] = b.get("bk_calls", 0) + 1
        b["bk_last"] = b["t"]
        if not b.get("headless") and not mute_sim:
            play_sound("horn_backup", 0.8)
            notify("PING: " + cands[0][1]["name"] + " is responding to your call for backup.", 3.5)
    return sent > 0 or q_sent

def update_backup(b, dt):
    for p in b.get("backup", []):
        if p["arrived"]:
            continue
        qrf_check_blockades(b, p, dt)
        p["left"] -= dt
        if p["left"] <= 0:
            p["arrived"] = True
            spawn_backup(b, p)

# ---- 0.5.9: field-size cap and waves ----
FIELD_CAPS = [60, 100, 160, 250, 400, 0]
def cap_label(v):
    return "UNLIMITED" if not v else str(v)

def apply_field_cap(b):
    cap = int(settings.get("field_cap", 0) or 0)
    b["wave"] = {"player": {"res": [], "n": 1, "size": 0}, "enemy": {"res": [], "n": 1, "size": 0}}
    if cap <= 0:
        return
    for side in ("player", "enemy"):
        us = [u for u in b["units"] if u.side == side and not u.support]
        W = b["wave"][side]
        W["size"] = min(cap, len(us))
        extra = len(us) - cap
        if extra <= 0:
            continue
        d = 1 if side == "player" else -1
        counts = {}
        for sq in b["squads"][side].values():
            counts[id(sq)] = len(sq["units"])
        cand = [u for u in us if not u.leader and u.kind != "Cavalry"]
        cand.sort(key=lambda u: (u.home[0] * d))          # rear-most first
        take = []
        for u in cand:
            if len(take) >= extra:
                break
            if counts[id(u.sq)] <= 4:
                continue
            counts[id(u.sq)] -= 1
            take.append(u)
        ids = set(id(u) for u in take)
        for u in take:
            u.sq["units"].remove(u)
            u.sq["start"] -= 1
            u.alive = False
        b["units"] = [u for u in b["units"] if id(u) not in ids]
        W["res"] = take
        W["cur"] = [u for u in b["units"] if u.side == side and not u.support]
        W["total"] = len(us)

def wave_reserve(b, side):
    W = (b.get("wave") or {}).get(side)
    return len(W["res"]) if W else 0

def release_wave(b, side, forced=False):
    W = b["wave"][side]
    cap = int(settings.get("field_cap", 0) or 0) or 9999
    on_field = sum(1 for u in b["units"] if u.side == side and not u.support and u.alive and u.state != "rout")
    room = max(0, cap - on_field)                         # the field is topped up to the cap, never past it
    if room <= 0 and not forced:
        return
    batch = W["res"][:max(1, room)]
    W["res"] = W["res"][len(batch):]
    d = 1 if side == "player" else -1
    for i, u in enumerate(batch):
        u.alive = True
        u.state = "fight"
        u.x = (-10.0 - (i % 6) * 9.0) if side == "player" else (WORLD_W + 10.0 + (i % 6) * 9.0)
        u.y = clamp(u.home[1] + random.uniform(-20, 20), 40, WORLD_H - 40)
        u.sq["units"].append(u)
        u.sq["start"] += 1
        b["units"].append(u)
    W["n"] += 1
    W["cur"] = [u for u in b["units"] if u.side == side and not u.support and u.alive and u.state != "rout"]
    W["size"] = len(W["cur"])
    name = "your" if side == "player" else "the enemy's"
    b["log"].append((b["t"], f"WAVE {W['n']}: {len(batch)} of {name} reserves march onto the field."))
    del b["log"][:-6]
    b["join_banner"] = (f"WAVE {W['n']} ({'YOURS' if side == 'player' else 'ENEMY'}) ENTERS THE FIELD", b["t"])
    if not b.get("headless") and not mute_sim and side == "player":
        play_sound("horn_backup", 0.7)
        notify(f"Wave {W['n']}: {len(batch)} fresh soldiers arrive.", 3.0)

def update_waves(b, dt):
    W = b.get("wave")
    if not W or b["over"] or b["t"] < DEPLOY_TIME + 2:
        return
    for side in ("player", "enemy"):
        w = W[side]
        if not w["res"]:
            continue
        alive = sum(1 for u in w["cur"] if u.alive and u.state != "rout")
        if alive <= 0.5 * max(1, w["size"]):
            release_wave(b, side)

def spawn_backup(b, p):
    recs = [by_id(i) for i in p["ids"]]
    recs = [s for s in recs if s and s["inj"] < 70]
    if not recs:
        return
    entries = entries_from(recs)
    assign_kits(entries)
    entries.sort(key=lambda r: -r["rank"])
    hpm = b.get("hpm_p") or {k: 1.0 for k in army}
    dmm = b.get("dmgm_p") or {k: 1.0 for k in army}
    units = make_formation("player", entries, hpm, dmm)
    sq_map = b["squads"]["player"]
    n_new = 0
    fresh = {}
    ey = [u.y for u in b["units"] if u.side == "enemy" and u.alive and not u.support]
    for i, u in enumerate(units):
        u.x = -10.0 - (i % 6) * 9.0                      # they arrive from our rear
        u.y = clamp(110 + (i * 37) % (WORLD_H - 220), 40, WORLD_H - 40)
        u.state = "fight"
        u.backup = True
        sq = fresh.get(u.kind)
        if sq is None:
            sq = {"kind": u.kind, "side": "player", "units": [], "order": "ADVANCE",
                  "pending": None, "order_t": -99.0, "flash": 0.0, "shock": 0.0, "routed": False,
                  "start": 0, "disc": float(u.disc), "form": u.kind != "Cavalry",
                  "ax": 60.0, "ay": WORLD_H / 2.0, "ax0": 60.0, "speed": u.speed, "backup": p["name"]}
            fresh[u.kind] = sq
            sq_map["%s+%s" % (u.kind, p.get("tag", p["legion"]))] = sq
        sq["units"].append(u)
        sq["start"] += 1
        u.sq = sq
        u.off = (-20.0 - (i % 4) * 14.0, u.home[1] - sq["ay"])
        b["units"].append(u)
        n_new += 1
        if not b.get("headless") and fx_on(b):
            spawn_fx(b, u.x, u.y + 4, "dust", 1)
    if units:
        main = b["cmd"]["player"]["Commander"]
        dep = Soldier("player", "Commander", -30.0, WORLD_H / 2.0, 1.0, 1.0, 1, 7, None, True)
        dep.deputy = True
        dep.name = p.get("cmd_name") or (legion_by_id(p["legion"]) or {}).get("cmd_name") or "Legion Commander"
        b["units"].append(dep)
        b["log"].append((b["t"], f"{dep.name} leads {p['name']} into the field."))
        if b["fallen"]["player"] and not b["repl_done"]["player"]:
            b["repl"]["player"] = min(b["repl"]["player"], 3.0)      # the legion commander takes the banner
        for u in units:
            u.disc = int(min(10, u.disc + 1))
    # Over the field cap? The rear-most newcomers wait in the next wave.
    cap = int(settings.get("field_cap", 0) or 0)
    W = (b.get("wave") or {}).get("player")
    if cap > 0 and W is not None and units:
        onf = [u for u in b["units"] if u.side == "player" and not u.support and u.alive]
        extra = len(onf) - cap
        if extra > 0:
            cnt = {id(sq): len(sq["units"]) for sq in fresh.values()}
            wait = []
            for u in sorted([u for u in units if not u.leader and u.kind != "Cavalry"], key=lambda u: -u.home[0]):
                if len(wait) >= extra:
                    break
                if u.sq is None or cnt.get(id(u.sq), 99) <= 4:
                    continue
                cnt[id(u.sq)] -= 1
                wait.append(u)
            wid = set(id(u) for u in wait)
            for u in wait:
                u.sq["units"].remove(u)
                u.sq["start"] -= 1
                u.alive = False
            b["units"] = [u for u in b["units"] if id(u) not in wid]
            n_new -= len(wait)
            if wait:
                if not W["res"]:
                    W["cur"] = [u for u in b["units"] if u.side == "player" and not u.support]
                    W["size"] = len(W["cur"])
                W["res"].extend(wait)
                b["log"].append((b["t"], "%d of them wait for the next wave." % len(wait)))
    for sq in fresh.values():
        if not sq["units"]:
            continue
        sq["ay"] = sum(u.y for u in sq["units"]) / len(sq["units"])
        cand = [u for u in sq["units"] if not u.support]
        ld = max(cand, key=leader_score)
        ld.leader = True
        sq["leader"] = ld
        # The commander points the second army at the enemy's weakest flank.
        if ey and sq["kind"] in ("Cavalry", "Infantry"):
            sq["order"] = "FLANK" if sq["kind"] == "Cavalry" else "ADVANCE"
            if sq["kind"] == "Cavalry":
                top = sum(1 for y in ey if y < WORLD_H / 2.0)
                sq["flank_to"] = WORLD_H / 2.0 - FLANK_DY if top <= len(ey) - top else WORLD_H / 2.0 + FLANK_DY
                for u in sq["units"]:
                    u.flank = sq["flank_to"]
    if n_new:
        b["n_units"]["player"] += n_new
        for k in b["start"]["player"]:
            b["start"]["player"][k] += sum(e["weight"] for e in entries if e["kind"] == k)
        b["log"].append((b["t"], f"{p['name']} arrives with {n_new} units!"))
        b["join_banner"] = (f"{p['name'].upper()} ARRIVES FROM THE REAR!", b["t"])
        del b["log"][:-6]
        if not b.get("headless") and not mute_sim:
            play_sound("horn_backup", 0.9)
            notify(p["name"] + " has arrived to reinforce the line!", 3.0)

# ---- drawing: weather, puddles, formation overlay, backup markers ----
_tint_cache = {}

def screen_tint(color, alpha):
    try:
        r = FIELD
        s = _tint_cache.get((r.w, r.h))
        if s is None:
            s = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            _tint_cache[(r.w, r.h)] = s
        s.fill((color[0], color[1], color[2], int(clamp(alpha, 0, 255))))
        canvas.blit(s, (r.x, r.y))
    except Exception:
        pass

def ground_color(b):
    base = (84, 112, 64)
    m = b.get("mud", 0.0)
    wx = b.get("weather")
    if wx == "Snow":
        k = 0.55
        return (int(base[0] + (205 - base[0]) * k), int(base[1] + (210 - base[1]) * k), int(base[2] + (214 - base[2]) * k))
    if wx in ("Fog", "Storm") and m <= 0:
        d = 0.75 if wx == "Storm" else 1.12
        return (min(255, int(base[0] * d + (30 if wx == "Fog" else 0))), min(255, int(base[1] * d + (30 if wx == "Fog" else 0))), min(255, int(base[2] * d + (30 if wx == "Fog" else 0))))
    if m > 0:
        k = min(0.75, m * 0.8)
        return (int(base[0] + (104 - base[0]) * k), int(base[1] + (82 - base[1]) * k), int(base[2] + (54 - base[2]) * k))
    return base

def draw_puddles(b, low):
    z = cam["zoom"]
    for (px, py, pr) in b.get("puddles", ()):
        sx, sy = w2s(px, py)
        if sx < FIELD.left - 30 or sx > FIELD.right + 30 or sy < FIELD.top - 20 or sy > FIELD.bottom + 20:
            continue
        pygame.draw.ellipse(canvas, (70, 84, 92), (int(sx - pr * z), int(sy - pr * 0.45 * z), int(pr * 2 * z), max(2, int(pr * 0.9 * z))))
        if not low:
            pygame.draw.ellipse(canvas, (118, 138, 150), (int(sx - pr * z), int(sy - pr * 0.45 * z), int(pr * 2 * z), max(2, int(pr * 0.9 * z))), 1)

def draw_weather(b):
    wx = b.get("weather", "Clear")
    if wx == "Clear":
        return
    t = b["t"]
    low = settings["graphics"] == "LOW"
    if wx == "Fog":
        if not low:
            for i in range(6):
                x = int((i * 137 + t * 14) % (FIELD.w + 160)) - 80
                y = FIELD.top + 20 + (i * 83) % (FIELD.h - 40)
                pygame.draw.ellipse(canvas, (214, 218, 220), (x, y, 150, 28), 1)
    elif wx in ("Rain", "Storm"):
        n = (22 if low else 46) if wx == "Rain" else (30 if low else 70)
        sp = 480 if wx == "Rain" else 700
        for i in range(n):
            x = int((i * 97 + t * (60 if wx == "Storm" else 20) + (t * sp * 0.2)) % FIELD.w)
            y = FIELD.top + int((i * 53 + t * sp) % FIELD.h)
            pygame.draw.line(canvas, (150, 172, 205), (x, y), (x - (7 if wx == "Storm" else 3), y + 11), 1)
        if wx == "Storm" and b.get("wx_flash", 0) > 0.12:
            screen_tint((255, 255, 255), 90)
    elif wx == "Snow":
        n = 25 if low else 55
        for i in range(n):
            x = int((i * 73 + t * 12 + 14 * math.sin(t * 0.8 + i)) % FIELD.w)
            y = FIELD.top + int((i * 41 + t * 38) % FIELD.h)
            pygame.draw.circle(canvas, (240, 244, 248), (x, y), 2 if i % 3 else 1)

FORM_BOX = {"player": (110, 170, 255), "enemy": (240, 120, 100)}

def overlay_visible(b):
    m = settings.get("overlay", "DEPLOY")
    if b.get("ov_toggle") is not None:
        return b["ov_toggle"]
    if m == "OFF":
        return False
    if m == "ALWAYS":
        return True
    return b["t"] < DEPLOY_TIME + 14.0

def draw_formation_overlay(b):
    if not overlay_visible(b):
        return
    z = cam["zoom"]
    for side in ("player", "enemy"):
        name = (b.get("layout") or {}).get(side)
        col = FORM_BOX[side]
        minx, miny, maxx, maxy = 9e9, 9e9, -9e9, -9e9
        for kind, sq in b["squads"][side].items():
            us = [u for u in sq["units"] if u.alive and u.state != "rout"]
            if not us:
                continue
            x0 = min(u.x for u in us) - 10
            x1 = max(u.x for u in us) + 10
            y0 = min(u.y for u in us) - 12
            y1 = max(u.y for u in us) + 10
            minx, miny, maxx, maxy = min(minx, x0), min(miny, y0), max(maxx, x1), max(maxy, y1)
            sx0, sy0 = w2s(x0, y0)
            sx1, sy1 = w2s(x1, y1)
            r = pygame.Rect(int(sx0), int(sy0), max(4, int(sx1 - sx0)), max(4, int(sy1 - sy0)))
            cl = max(3, min(10, r.w // 4, r.h // 4))
            for (cx, cy, dx, dy) in ((r.x, r.y, 1, 1), (r.right, r.y, -1, 1), (r.x, r.bottom, 1, -1), (r.right, r.bottom, -1, -1)):
                pygame.draw.line(canvas, col, (cx, cy), (cx + dx * cl, cy), 1)
                pygame.draw.line(canvas, col, (cx, cy), (cx, cy + dy * cl), 1)
            draw_text(f"{kind[:3].upper()} {len(us)}", r.x + 2, r.y - 11, col, TINY)
        if name and maxx > 0:
            sx, sy = w2s((minx + maxx) / 2.0, miny)
            label = name.upper()
            draw_text(label, int(sx) - len(label) * 3, max(FIELD.top + 2, int(sy) - 26 - (0 if side == "player" else 0)), col, SMALL)

def draw_backup_markers(b):
    t = b["t"]
    nd = b.get("bk_need")
    row = 0
    for p in b.get("backup", ()):
        if p["arrived"]:
            continue
        pulse = 4 + int(3 * math.sin(t * 6))
        y = FIELD.top + 60 + row * 30
        row += 1
        pygame.draw.polygon(canvas, (255, 214, 90), [(FIELD.left + 6, y - 14), (FIELD.left + 34 + pulse, y), (FIELD.left + 6, y + 14)])
        draw_text(f"{p['name']} {int(p['left'])}s", FIELD.left + 40, y - 8, (255, 230, 150), TINY)
        if nd:
            # The legion is drawn on its way: a dotted line from our rear to the squad that needs it.
            k = clamp(1.0 - p["left"] / max(1.0, p["eta"]), 0.0, 1.0)
            ex, ey = w2s(nd[0], nd[1])
            sx0, sy0 = FIELD.left + 20, FIELD.top + 160
            for i in range(12):
                f0 = i / 12.0
                if int(f0 * 12) % 2 == 0:
                    pygame.draw.line(canvas, (255, 214, 90), (sx0 + (ex - sx0) * f0, sy0 + (ey - sy0) * f0),
                                     (sx0 + (ex - sx0) * (f0 + 0.04), sy0 + (ey - sy0) * (f0 + 0.04)), 1)
            mx, my = sx0 + (ex - sx0) * k, sy0 + (ey - sy0) * k
            pygame.draw.circle(canvas, (255, 214, 90), (int(mx), int(my)), 6)
            pygame.draw.circle(canvas, (60, 44, 10), (int(mx), int(my)), 6, 2)
            pygame.draw.circle(canvas, (255, 214, 90), (int(ex), int(ey)), 14 + pulse, 2)
            draw_text("HELP", int(ex) - 14, int(ey) - 30, (255, 230, 150), TINY)
    jb = b.get("join_banner")
    if jb and t - jb[1] < 5.0:
        pygame.draw.rect(canvas, (60, 44, 10), (FIELD.centerx - 190, FIELD.top + 30, 380, 26), border_radius=6)
        pygame.draw.rect(canvas, (255, 214, 90), (FIELD.centerx - 190, FIELD.top + 30, 380, 26), 2, border_radius=6)
        draw_text(jb[0], FIELD.centerx - 180, FIELD.top + 35, (255, 230, 150), SMALL)
    if b.get("bk_req") and t - b["bk_req"][0] < 6.0:
        draw_text("REQUESTING BACKUP (" + b["bk_req"][1] + ")", FIELD.left + 300, FIELD.top + 6, (255, 220, 120), SMALL)

# -------------------- 0.5.5: RECRUITING OFFICE, COMMAND POST, SHIRT COLOURS, NUMBER PAD ------------

SHIRT_COLORS = [("Default", None), ("Red", (200, 60, 55)), ("Orange", (224, 134, 48)),
                ("Yellow", (228, 205, 70)), ("Lime", (140, 200, 70)), ("Green", (60, 150, 80)),
                ("Teal", (50, 160, 160)), ("Sky", (90, 170, 230)), ("Blue", (60, 95, 200)),
                ("Purple", (130, 80, 190)), ("Pink", (225, 120, 170)), ("White", (235, 235, 230)),
                ("Black", (50, 50, 56)), ("Brown", (130, 92, 60))]
team_colors = {"sec": 0, "grd": 0, "leg": 0}
recruit_targets = {"Infantry": 0, "Archers": 0, "Spearmen": 0, "Cavalry": 0}
duty_targets = {}
numpad = None
_ro_t = [0.0]
_cp_t = [0.0]
_ro_acc = [0, 0.0]

def shirt_rgb(idx):
    try:
        return SHIRT_COLORS[int(idx)][1]
    except Exception:
        return None

def duty_tint(duty):
    # Shirt colour for a soldier on this duty (None = the normal army blue).
    try:
        if duty.startswith("leg:"):
            L = legion_by_id(int(duty[4:]))
            idx = L.get("color") if L and L.get("color") else team_colors["leg"]
        elif duty.startswith("grd"):
            idx = team_colors["grd"]
        elif duty.startswith("esc") or duty.startswith("sec"):
            idx = team_colors["sec"]
        else:
            return None
        return shirt_rgb(idx)
    except Exception:
        return None

def recruit_quiet(unit, amount):
    info = RECRUIT[unit]
    gold, food = info["cost"]
    if not recruit_unlocked(unit) or capacity_left() <= 0 or available_population() <= 0:
        return 0
    n = min(amount, available_population(), capacity_left(),
            (resources["Gold"] - 20) // gold, (resources["Food"] - 30) // food)
    if n <= 0:
        return 0
    resources["Gold"] -= gold * n
    resources["Food"] -= food * n
    add_soldiers(unit, 1, n)
    return n

def recruit_office_tick(dt):
    lv = blevels["Recruiting Office"]
    if lv <= 0:
        return
    _ro_t[0] += dt
    if _ro_t[0] < max(3.0, 12.0 - 3.0 * lv):
        return
    _ro_t[0] = 0.0
    got = 0
    for kind in UNIT_ORDER:
        want = recruit_targets.get(kind, 0)
        if want > 0 and army[kind] < want:
            got += recruit_quiet(kind, min(2 * lv, want - army[kind]))
    if got:
        _ro_acc[0] += got
        play_sound("recruit", 0.35)
        if _ro_acc[0] >= 10 or year_timer - _ro_acc[1] > 30 or _ro_acc[1] > year_timer:
            log_event(f"Recruiting Office signed up {_ro_acc[0]} soldiers to keep the army at strength.")
            _ro_acc[0] = 0
            _ro_acc[1] = year_timer

def duty_target_mode(duty):
    return "legion" if duty.startswith("leg:") else "guard"

def duty_target_valid(duty):
    if duty.startswith("leg:"):
        return legion_by_id(int(duty[4:])) is not None
    if duty == "qrf":
        return True
    if duty.startswith("grd:"):
        try:
            x, y = [int(v) for v in duty[4:].split(",")]
            return territories[y][x]["owner"] == 1
        except Exception:
            return False
    return False

def command_post_tick(dt):
    for d in [d for d in duty_targets if not duty_target_valid(d)]:
        del duty_targets[d]
    lv = blevels["Command Post"]
    if lv <= 0 or not duty_targets:
        return
    _cp_t[0] += dt
    if _cp_t[0] < max(4.0, 14.0 - 3.0 * lv):
        return
    _cp_t[0] = 0.0
    sent = 0
    for duty, want in list(duty_targets.items()):
        have = duty_count(duty)
        if have >= want or reserve_count() <= 3:
            continue
        n = min(2 * lv, want - have, reserve_count() - 3)
        sent += assign_duty(duty, n, duty_target_mode(duty))
    if sent:
        play_sound("click", 0.3)

def duty_target_text(duty):
    v = duty_targets.get(duty, 0)
    return f"KEEP {v}" if v else "KEEP: -"

def play_click(key):
    if not audio["ready"]:
        init_audio()
    if not key.startswith("NP_") or key in ("NP_OK", "NP_CANCEL"):
        play_sound("click", 0.25)
    return False

# ---- number pad popup ----
def open_numpad(title, kind, arg, cur=0, mx=999):
    global numpad
    numpad = {"title": title, "kind": kind, "arg": arg, "val": str(cur) if cur else "", "max": mx}

def draw_numpad():
    r = pygame.Rect(320, 120, 320, 400)
    blockers.append(pygame.Rect(0, 0, LOGICAL_W, LOGICAL_H))
    pygame.draw.rect(canvas, (20, 22, 18), r, border_radius=10)
    pygame.draw.rect(canvas, COLORS["gold"], r, 3, border_radius=10)
    draw_text(numpad["title"], r.x + 14, r.y + 10, COLORS["gold"], SMALL)
    draw_text("Type a number. 0 turns it off.", r.x + 14, r.y + 34, COLORS["grey"], TINY)
    pygame.draw.rect(canvas, (50, 54, 46), (r.x + 20, r.y + 58, 280, 44), border_radius=6)
    draw_text(numpad["val"] or "0", r.x + 34, r.y + 66, COLORS["white"], FONT)
    for i in range(9):
        button(f"NP_{i + 1}", str(i + 1), r.x + 20 + (i % 3) * 96, r.y + 114 + (i // 3) * 52, 88, 44, f=FONT)
    button("NP_DEL", "DEL", r.x + 20, r.y + 270, 88, 44, (110, 70, 50), SMALL)
    button("NP_0", "0", r.x + 116, r.y + 270, 88, 44, f=FONT)
    button("NP_OK", "OK", r.x + 212, r.y + 270, 88, 44, COLORS["green"], SMALL)
    button("NP_CANCEL", "CANCEL", r.x + 20, r.y + 330, 280, 40, (120, 60, 50), SMALL)

def numpad_apply(kind, arg, v):
    if kind == "quota":
        quota_targets[arg] = max(0, v)
        notify("%s quota set to %d." % (arg, v), 3.0)
    elif kind == "recruit":
        recruit_targets[arg] = v
        if blevels["Recruiting Office"] <= 0 and v:
            notify("Target saved. Build a Recruiting Office to start hiring.", 4.0)
        else:
            notify(f"{arg}: the office will keep {v} in the army." if v else f"{arg}: auto-recruiting off.", 3.0)
    elif kind == "duty":
        if v:
            duty_targets[arg] = v
        else:
            duty_targets.pop(arg, None)
        if blevels["Command Post"] <= 0 and v:
            notify("Target saved. Build a Command Post to keep units posted.", 4.0)

def numpad_button(key):
    global numpad
    if key.startswith("AUTOREC_"):
        k = key[8:]
        open_numpad(f"KEEP THIS MANY {k.upper()}", "recruit", k, recruit_targets.get(k, 0), 9999)
    elif key.startswith("QSET_"):
        nm = key[5:]
        open_numpad("QUOTA FOR " + nm.upper()[:22], "quota", nm, quota_targets.get(nm, 0), 9999999)
    elif key.startswith("DT_GRD_"):
        _, _, x, y = key.split("_")
        d = tile_key("grd", int(x), int(y))
        open_numpad("GUARDS TO KEEP POSTED HERE", "duty", d, duty_targets.get(d, 0), 200)
    elif key == "DT_LEG":
        if sel_legion:
            d = "leg:%d" % sel_legion
            open_numpad("SOLDIERS TO KEEP IN THIS LEGION", "duty", d, duty_targets.get(d, 0), 200)
    elif numpad is not None and key.startswith("NP_"):
        if key == "NP_CANCEL":
            numpad = None
        elif key == "NP_DEL":
            numpad["val"] = numpad["val"][:-1]
        elif key == "NP_OK":
            v = int(numpad["val"] or "0")
            numpad_apply(numpad["kind"], numpad["arg"], int(clamp(v, 0, numpad["max"])))
            numpad = None
        else:
            if len(numpad["val"]) < len(str(numpad["max"])):
                numpad["val"] = (numpad["val"] + key[3:]).lstrip("0")
    elif key.startswith("TC_"):
        _, grp, i = key.split("_")
        if grp == "leg":
            L = legion_by_id(sel_legion) if sel_legion else None
            if L is not None:
                L["color"] = int(i)
        else:
            team_colors[grp] = int(i)
    else:
        return False
    return True

def draw_swatches(grp, x, y, cur, label, cols=14):
    draw_text(label, x, y - 18, COLORS["gold"], TINY)
    for i, (nm, rgb) in enumerate(SHIRT_COLORS):
        r = pygame.Rect(x + (i % cols) * 27, y + (i // cols) * 27, 24, 24)
        if rgb is None:
            pygame.draw.rect(canvas, COLORS["player"], r)
            pygame.draw.line(canvas, (20, 20, 20), (r.x, r.bottom), (r.right, r.y), 2)
        else:
            pygame.draw.rect(canvas, rgb, r)
        pygame.draw.rect(canvas, COLORS["white"] if i == cur else (20, 20, 20), r, 3 if i == cur else 1)
        buttons[f"TC_{grp}_{i}"] = r
    if cols >= 14:
        draw_text("Shirt: " + SHIRT_COLORS[cur][0], x + 14 * 27 + 4, y + 5, COLORS["white"], TINY)
    else:
        draw_text(SHIRT_COLORS[cur][0], x + 200, y - 18, COLORS["white"], TINY)

# -------------------- 0.5.6: SEVERAL BATTLES AT ONCE ---------------------

bg_battles = []            # battles running in the background while you watch another

def active_battles():
    out = [battle] if battle is not None and battle["result"] is None else []
    return out + [b for b in bg_battles if b["result"] is None]

def battle_ids_in_use():
    s = set()
    for b in active_battles() + list(fast_jobs):
        if b.get("scn"):
            s.update(b["scn"].get("ids", []))
        s.update(b.get("backup_ids", ()))
        for u in b["units"]:
            if u.side == "player" and not u.support:
                s.update(u.sids)
    return s

def free_reserve():
    used = battle_ids_in_use()
    return sum(1 for s in roster if s["duty"] == "reserve" and s["inj"] < 70 and s["id"] not in used)

def main_battle_on(x, y):
    return any((not b.get("scn")) and tuple(b["target"]) == (x, y) for b in active_battles())

def park_current():
    # Keep the battle you were watching running in the background.
    global battle
    if battle is not None and battle["result"] is None and battle not in bg_battles:
        battle["bg_since"] = battle["t"]
        bg_battles.append(battle)

def switch_battle(i):
    global battle, battle_paused
    if i < 0 or i >= len(bg_battles):
        return
    nb = bg_battles.pop(i)
    park_current()
    battle = nb
    battle_paused = False
    reset_camera()

def update_bg_battles(dt):
    global mute_sim, battle_report
    todo = list(bg_battles)
    if battle is not None and battle["result"] is None and state not in ("BATTLE", "DEPLOY") and not battle_paused:
        todo.append(battle)                  # the fight you walked away from keeps going
    for b in todo:
        b["acc"] = b.get("acc", 0.0) + dt
        steps = 0
        mute_sim = True
        b["headless"] = True
        while b["acc"] >= SIM_DT and steps < 6 and not (b["over"] and b["end_timer"] <= 0):
            battle_step(b, SIM_DT)
            b["acc"] -= SIM_DT
            steps += 1
        if steps >= 6:
            b["acc"] = 0.0
        b["headless"] = False
        mute_sim = False
        if b.get("pvp") and mp["on"]:
            mp_battle_tick(b, dt)
        del b["sfx"][:]
        if b["over"] and b["end_timer"] <= 0:
            prev = battle_report
            finalize_battle(b)
            if b in bg_battles:
                battle_report = prev
                bg_battles.remove(b)
            res = b["result"]
            log_event(f"Battle for {b['name']}: {res['outcome']}.", True)
            notify(f"Battle for {b['name']} ended: {res['outcome']}.", 5.0)
            if not b.get("scn") and res["outcome"] == "VICTORY":
                pass

# ---- 0.6.2: headless battles are simulated a little every frame, so the game never freezes ----
fast_jobs = []

def run_fast_async(b, done):
    b["fast_done"] = done
    b["fast_steps"] = 0
    fast_jobs.append(b)

def update_fast_jobs(budget=0.010):
    global mute_sim
    if not fast_jobs:
        return
    t0 = time.perf_counter()
    finished = []
    mute_sim = True
    try:
        while fast_jobs and time.perf_counter() - t0 < budget:
            b = fast_jobs[0]
            for _ in range(8):
                if (b["over"] and b["end_timer"] <= 0) or b["fast_steps"] >= 12000:
                    break
                battle_step(b, SIM_DT)
                b["fast_steps"] += 1
            if (b["over"] and b["end_timer"] <= 0) or b["fast_steps"] >= 12000:
                fast_jobs.pop(0)
                finished.append(b)
    finally:
        mute_sim = False
    for b in finished:
        del b["sfx"][:]
        cb = b.pop("fast_done", None)
        if cb:
            cb(b)

def battle_switch_buttons():
    # small list of the other fights, top right of the battle screen
    y = FIELD.top + 8
    for i, ob in enumerate(bg_battles):
        pa, pe = active_hp(ob, "player"), max(1.0, active_hp(ob, "enemy"))
        pct = int(100 * pa / (pa + pe))
        button(f"BSW_{i}", f"{ob['name'][:14]}  {pct}%", FIELD.right - 190, y, 184, 24,
               COLORS["green"] if pct >= 50 else COLORS["red"], TINY)
        y += 28
    if bg_battles:
        draw_text(f"{len(bg_battles)} other battle(s) running", FIELD.right - 190, y + 2, COLORS["gold"], TINY)

# -------------------- RESOURCE BREAKDOWN PANEL --------------------
res_panel = False
res_hist = []          # [(playtime-ish seconds, {resource: amount})]
res_clock = 0.0

def sample_resources(dt):
    global res_clock
    res_clock += dt
    if res_clock < 5.0:
        return
    res_clock = 0.0
    now = (res_hist[-1][0] + 5.0) if res_hist else 0.0
    res_hist.append((now, dict(resources)))
    if len(res_hist) > 13:
        del res_hist[0]

def resource_rate(name):
    # Net change per minute over the recent window (includes spending).
    if len(res_hist) < 2:
        return None
    t0, r0 = res_hist[0]
    t1, r1 = res_hist[-1]
    if t1 - t0 < 4.9:
        return None
    return (r1.get(name, 0) - r0.get(name, 0)) * 60.0 / (t1 - t0)

def draw_res_panel():
    r = pygame.Rect(150, 58, 660, 480)
    button("RES_CLOSE_BG", "", 0, 0, LOGICAL_W, LOGICAL_H, (0, 0, 0))
    panel((r.x, r.y, r.w, r.h))
    buttons["RES_BOX"] = r
    draw_text("RESOURCES, INCOME & UPKEEP", r.x + 16, r.y + 10, COLORS["gold"], FONT)
    button("RES_CLOSE", "CLOSE", r.right - 96, r.y + 8, 84, 32, COLORS["panel2"], SMALL)
    draw_text("Resource", r.x + 16, r.y + 50, COLORS["grey"], TINY)
    draw_text("Stock", r.x + 200, r.y + 50, COLORS["grey"], TINY)
    draw_text("Net / min (recent)", r.x + 290, r.y + 50, COLORS["grey"], TINY)
    draw_text("Notes", r.x + 440, r.y + 50, COLORS["grey"], TINY)
    notes = {"Food": f"eaten: {max(1, population // 15) + army_total() // 10} per 5s",
             "Gold": f"taxes {collect_taxes_preview()} per 5s",
             "Wood": "Farm, Lumber Camp", "Stone": "Workshop, Mine",
             "Iron Ore": "Mine, Bloomery", "Copper": "Mine, Bronze Foundry",
             "Tin": "Mine, Foundry", "Leather": "Farm herds",
             "Charcoal": "Lumber Camp, Farm", "Refined Iron": "Bloomery",
             "High-Carbon Steel": "Finery Forge", "Mono-Steel": "Blast Furnace"}
    y = r.y + 70
    for name in resources:
        rate = resource_rate(name)
        rs = "..." if rate is None else ("%+.0f" % rate)
        col = COLORS["white"] if rate is None or abs(rate) < 0.5 else (COLORS["green"] if rate > 0 else (230, 110, 100))
        draw_text(name, r.x + 16, y, COLORS["white"], TINY)
        draw_text(str(resources[name]), r.x + 200, y, COLORS["gold"], TINY)
        draw_text(rs, r.x + 290, y, col, TINY)
        draw_text(notes.get(name, ""), r.x + 440, y, COLORS["grey"], TINY)
        y += 21
    y += 8
    draw_text("UPKEEP", r.x + 16, y, COLORS["gold"], SMALL)
    y += 24
    eat = max(1, population // 15) + army_total() // 10
    lines = [f"People {population}/{population_cap} and the army ({army_total()}) eat {eat} food every 5 seconds.",
             f"Unrest {int(unrest)}%. Territory rent, convoy losses and purchases show in the net rate.",
             "Net rate = stock change over the last minute, so spending lowers it. It fills after about 10 seconds."]
    for ln in lines:
        draw_text(ln[:95], r.x + 16, y, COLORS["white"], TINY)
        y += 20

def collect_taxes_preview():
    try:
        return int(collect_taxes())
    except Exception:
        return "?"

# -------------------- FIELD LEADERS (0.5.8) --------------------
def leader_score(u):
    return (u.rank, u.skill, u.disc, u.hp)

def assign_leaders(b):
    # The commander gives each squad to its best man: highest rank, then skill and discipline.
    for side in ("player", "enemy"):
        for key, sq in b["squads"][side].items():
            cand = [u for u in sq["units"] if u.alive and not u.support and u.state != "rout"]
            if not cand:
                continue
            old = sq.get("leader")
            if old is not None:
                old.leader = False
            ld = max(cand, key=leader_score)
            ld.leader = True
            sq["leader"] = ld
            sq["promote_t"] = None
    b["leader_t"] = 0.0
    if not b.get("headless"):
        lds = [sq["leader"] for sq in b["squads"]["player"].values() if sq.get("leader")]
        if lds:
            best = max(lds, key=leader_score)
            b["log"].append((0.0, f"Squad leaders named; {best.name} (rank {best.rank}) is the best."))

def leader_fall(b, u):
    sq = None
    for s in b["squads"][u.side].values():
        if s.get("leader") is u:
            sq = s
            break
    if sq is None:
        return
    u.leader = False
    sq["leader"] = None
    sq["shock"] = max(sq.get("shock", 0.0), 1.2)
    sq["promote_t"] = 6.0
    if u.side == "player" and not b.get("headless"):
        b["log"].append((b["t"], f"{sq['kind']} leader {u.name} falls!"))
        notify(f"A {sq['kind'].lower()} leader has fallen.", 2.5)

def update_leaders(b, dt):
    b["leader_t"] = b.get("leader_t", 0.0) - dt
    for side in ("player", "enemy"):
        for sq in b["squads"][side].values():
            if sq.get("promote_t") is not None:
                sq["promote_t"] -= dt
                if sq["promote_t"] <= 0:
                    cand = [u for u in sq["units"] if u.alive and not u.support and u.state != "rout"]
                    sq["promote_t"] = None
                    if cand:
                        ld = max(cand, key=leader_score)
                        ld.leader = True
                        sq["leader"] = ld
                        if side == "player" and not b.get("headless"):
                            b["log"].append((b["t"], f"{ld.name} takes over the {sq['kind'].lower()}."))
    if b["leader_t"] > 0:
        return
    b["leader_t"] = 1.0
    for side in ("player", "enemy"):
        for sq in b["squads"][side].values():
            ld = sq.get("leader")
            live = ld is not None and ld.alive and ld.state != "rout"
            for u in sq["units"]:
                if not u.alive or u.support:
                    continue
                want = (1.12 if (u.side == "player" and has_doc("eye")) else 1.07) if live and abs(u.x - ld.x) < 90 and abs(u.y - ld.y) < 90 else 1.0
                if want != u.aura:
                    u.dmg *= want / u.aura
                    u.aura = want

# -------------------- DRAW: COMMON --------------------------

NAV_ITEMS = [("NAV_KINGDOM", "KINGDOM"), ("NAV_RECRUIT", "RECRUIT"),
             ("NAV_ARMORY", "ARMORY"), ("NAV_TECH", "RESEARCH"),
             ("NAV_MAP", "WORLD MAP"), ("NAV_ECON", "TREASURY"), ("NAV_ARMY", "ARMY")]

def draw_topbar():
    pygame.draw.rect(canvas, COLORS["panel"], (0, 0, LOGICAL_W, 52))
    for i, (key, label) in enumerate(NAV_ITEMS):
        active = {"NAV_KINGDOM": "KINGDOM", "NAV_RECRUIT": "RECRUIT",
                  "NAV_ARMORY": "ARMORY", "NAV_TECH": "TECH",
                  "NAV_MAP": "MAP", "NAV_ECON": "ECON", "NAV_ARMY": "ARMY"}[key] in (state, "ARMY" if state == "BATTLE" else "")
        button(key, label, 8 + i * 100, 7, 96, 38,
               COLORS["green"] if active else COLORS["panel2"])
    button("NAV_MENU", "MENU", 890, 7, 62, 38, COLORS["panel2"])
    button("NAV_HELP", "?", 858, 7, 28, 38, COLORS["blue"])
    button("RES_OPEN", "", 708, 4, 108, 44, COLORS["panel"])
    draw_text(f"G {short_num(resources['Gold'])} F {short_num(resources['Food'])}", 712, 10, COLORS["white"], SMALL)
    draw_text(f"W {short_num(resources['Wood'])}  S {short_num(resources['Stone'])}", 712, 30, COLORS["white"], TINY)
    if mp["on"]:
        flash = bool(mp["props"] or mp["trades"]) and (pygame.time.get_ticks() // 300) % 2 == 0
        button("NAV_DIPLO", "MP", 820, 7, 34, 38, COLORS["red"] if flash else (COLORS["green"] if state == "MPDIPLO" else COLORS["panel2"]), TINY)
    else:
        draw_text(f"Y{year}", 822, 17, COLORS["gold"], SMALL)

def draw_notice():
    if message_timer > 0:
        x, y = (330, FIELD.bottom - 30) if state == "BATTLE" else (340, 564)
        pygame.draw.rect(canvas, (25, 25, 22), (x, y, 600, 26), border_radius=6)
        draw_text(message[:95], x + 10, y + 7, COLORS["gold"], TINY)

# -------------------- DRAW: KINGDOM -------------------------

CAT_COLORS = {"Residential": (169, 112, 70), "Agriculture": (174, 155, 75),
              "Military": (135, 75, 60), "Industry": (105, 110, 118),
              "Defense": (120, 120, 125), "Administration": (140, 110, 150)}

def building_color(kind):
    special = {"Keep": (155, 145, 125), "Armory": (100, 115, 135),
               "Master Armory": (125, 105, 145)}
    if kind in special:
        return special[kind]
    return CAT_COLORS.get(BUILDINGS.get(kind, {}).get("cat"), COLORS["grey"])

def tile_rect(x, y):
    return pygame.Rect(TILE_GX + x * TILE_PX, TILE_GY + y * TILE_PY, TILE_W, TILE_H)

def building_abbr(kind):
    words = kind.split()
    return "".join(w[0] for w in words) if len(words) > 1 else kind[:2].upper()

def _poly(pts, col, edge=(30, 28, 24)):
    pygame.draw.polygon(canvas, col, pts)
    pygame.draw.polygon(canvas, edge, pts, 1)

NEW_ICONS = {"Cottage", "Townhouse", "Fishing Hut", "Orchard", "Windmill", "Hunting Lodge", "Tannery",
             "Charcoal Kiln", "Carpenter", "Stonemason", "Weaver", "Armorer", "Quartermaster"}

def draw_new_icon(kind, r, col):
    cx, cy = r.centerx, r.centery
    x0, x1, y0, y1 = r.x + 8, r.right - 8, r.y + 7, r.bottom - 8
    R = pygame.draw.rect
    roof = (150, 70, 55)
    if kind in ("Cottage", "Townhouse"):
        h = 1 if kind == "Cottage" else 2
        R(canvas, col, (cx - 8, y1 - 9 * h - 3, 16, 9 * h + 3))
        _poly([(cx - 10, y1 - 9 * h - 3), (cx, y0 + (4 if h == 1 else 0)), (cx + 10, y1 - 9 * h - 3)], roof)
        R(canvas, (240, 210, 120), (cx - 5, y1 - 8, 4, 4))
        if h == 2:
            R(canvas, (240, 210, 120), (cx + 1, y1 - 17, 4, 4))
    elif kind == "Fishing Hut":
        pygame.draw.polygon(canvas, (70, 130, 190), [(x0 - 2, y1), (x1 + 2, y1), (x1, y1 - 7), (x0, y1 - 7)])
        R(canvas, (150, 105, 62), (cx - 7, cy - 8, 14, 10))
        _poly([(cx - 9, cy - 8), (cx, y0 - 1), (cx + 9, cy - 8)], roof)
        pygame.draw.ellipse(canvas, (200, 200, 210), (x1 - 12, y1 - 5, 10, 4))
    elif kind == "Orchard":
        for k in range(3):
            tx = x0 + 4 + k * 10
            R(canvas, (100, 70, 40), (tx, cy + 2, 3, 10))
            pygame.draw.circle(canvas, (70, 140, 60), (tx + 1, cy), 6)
            pygame.draw.circle(canvas, (210, 60, 50), (tx - 1, cy - 1), 2)
    elif kind == "Windmill":
        R(canvas, (200, 190, 170), (cx - 5, cy - 2, 10, y1 - cy + 2))
        _poly([(cx - 6, cy - 2), (cx, cy - 8), (cx + 6, cy - 2)], roof)
        for dx, dy in ((-10, -10), (10, -10), (-10, 10), (10, 10)):
            pygame.draw.line(canvas, (235, 235, 225), (cx, cy - 5), (cx + dx, cy - 5 + dy), 2)
    elif kind == "Hunting Lodge":
        R(canvas, (110, 80, 50), (x0 + 2, cy - 2, x1 - x0 - 4, y1 - cy + 2))
        _poly([(x0, cy - 2), (cx, y0 + 2), (x1, cy - 2)], (80, 110, 60))
        pygame.draw.line(canvas, (230, 230, 220), (cx - 3, cy + 2), (cx + 4, cy + 8), 1)
        pygame.draw.line(canvas, (230, 230, 220), (cx + 3, cy + 2), (cx - 4, cy + 8), 1)
    elif kind == "Tannery":
        R(canvas, (150, 110, 70), (x0, cy - 3, x1 - x0, y1 - cy + 3))
        for k in range(3):
            R(canvas, (190, 140, 90), (x0 + 3 + k * 9, cy - 9, 7, 12))
    elif kind == "Charcoal Kiln":
        pygame.draw.ellipse(canvas, (50, 46, 44), (x0, cy - 6, x1 - x0, y1 - cy + 6))
        pygame.draw.circle(canvas, (210, 210, 210), (cx, y0 + 2), 3)
        pygame.draw.circle(canvas, (170, 170, 170), (cx + 3, y0 - 1), 2)
    elif kind == "Carpenter":
        for k in range(3):
            R(canvas, (205, 165, 105), (x0, y1 - 5 - k * 5, x1 - x0, 4))
        pygame.draw.line(canvas, (210, 210, 215), (x1 - 4, y0), (x1 - 12, cy - 2), 2)
    elif kind == "Stonemason":
        R(canvas, (150, 150, 156), (x0, cy, 14, y1 - cy))
        R(canvas, (190, 190, 196), (x0 + 12, cy + 4, 14, y1 - cy - 4))
        pygame.draw.line(canvas, (110, 80, 50), (x1 - 8, y0), (x1 - 2, cy), 2)
    elif kind == "Weaver":
        R(canvas, (120, 85, 50), (x0, y0, x1 - x0, y1 - y0), 2)
        for k in range(4):
            pygame.draw.line(canvas, (200, 60, 70) if k % 2 else (230, 200, 70), (x0 + 3 + k * 6, y0 + 2), (x0 + 3 + k * 6, y1 - 2), 2)
    elif kind == "Armorer":
        _poly([(cx - 8, cy - 8), (cx + 8, cy - 8), (cx + 8, cy + 3), (cx, y1), (cx - 8, cy + 3)], (180, 185, 195))
        R(canvas, COLORS["gold"], (cx - 1, cy - 6, 2, 10))
    elif kind == "Quartermaster":
        R(canvas, (150, 110, 60), (x0, cy - 2, 13, 12))
        R(canvas, (150, 110, 60), (x0 + 13, cy + 4, 13, 8))
        R(canvas, (60, 40, 20), (x0, cy - 2, 13, 12), 1)
        pygame.draw.circle(canvas, COLORS["gold"], (x1 - 4, y0 + 5), 5)

def draw_building_icon(kind, r, col):
    if kind in NEW_ICONS:
        draw_new_icon(kind, r, col)
        return
    # Each building type gets its own silhouette so the settlement reads at a glance.
    cx, cy = r.centerx, r.centery
    x0, x1, y0, y1 = r.x + 8, r.right - 8, r.y + 7, r.bottom - 8
    dark = shade(col, 0.6)
    light = shade(col, 1.25)
    edge = (30, 28, 24)
    R = pygame.draw.rect
    if kind in ("House", "Manor"):
        big = kind == "Manor"
        R(canvas, col, (x0 + 3, cy - 2, x1 - x0 - 6, y1 - cy + 2))
        _poly([(x0, cy - 1), (cx, y0 - (1 if big else 0)), (x1, cy - 1)], (150, 70, 55))
        R(canvas, dark, (cx - 3, y1 - 9, 6, 9))
        if big:
            R(canvas, light, (x0 + 6, cy + 2, 6, 6))
            R(canvas, light, (x1 - 12, cy + 2, 6, 6))
            R(canvas, dark, (x1 - 10, y0 - 1, 4, 8))
    elif kind in ("Farm", "Granary"):
        if kind == "Farm":
            for k in range(4):
                R(canvas, (170 + k * 8, 150, 60), (x0, y0 + 2 + k * 8, x1 - x0, 5))
            R(canvas, (130, 70, 50), (x1 - 10, y0, 10, 9))
        else:
            R(canvas, col, (cx - 9, cy - 4, 18, y1 - cy + 4))
            pygame.draw.ellipse(canvas, light, (cx - 9, cy - 10, 18, 12))
            pygame.draw.ellipse(canvas, edge, (cx - 9, cy - 10, 18, 12), 1)
    elif kind in ("Barracks", "Muster Yard", "Town Garrison", "Royal Drill Hall"):
        R(canvas, col, (x0, cy - 3, x1 - x0, y1 - cy + 3))
        R(canvas, dark, (x0, cy - 5, x1 - x0, 4))
        pygame.draw.line(canvas, edge, (x0 + 4, y0 + 1), (x0 + 4, cy - 5), 2)
        _poly([(x0 + 4, y0 + 1), (x0 + 14, y0 + 4), (x0 + 4, y0 + 7)], (200, 60, 50))
        if kind != "Barracks":
            for k in range(1 + (kind == "Royal Drill Hall") + (kind == "Town Garrison")):
                pygame.draw.line(canvas, light, (x0 + 14 + k * 8, y1 - 2), (x0 + 22 + k * 8, cy), 2)
    elif kind in ("Stables", "Archery Range"):
        if kind == "Stables":
            _poly([(x0, cy), (cx, y0), (x1, cy)], (140, 100, 60))
            R(canvas, col, (x0 + 2, cy, x1 - x0 - 4, y1 - cy))
            R(canvas, dark, (cx - 5, cy + 3, 10, y1 - cy - 3))
            pygame.draw.line(canvas, edge, (cx, cy + 3), (cx, y1), 1)
        else:
            for k in range(3):
                pygame.draw.circle(canvas, (235, 225, 200) if k % 2 == 0 else (200, 70, 60),
                                   (cx + 6, cy), 12 - k * 4)
            pygame.draw.line(canvas, (230, 230, 210), (x0, y1 - 3), (cx + 5, cy), 1)
            _poly([(x0, y1 - 6), (x0 + 5, y1 - 3), (x0, y1)], light)
    elif kind in ("Workshop", "Blacksmith", "Bronze Foundry", "Bloomery", "Pattern Forge",
                  "Finery Forge", "Blast Furnace", "Fletcher", "Bowyer Guild"):
        R(canvas, col, (x0, cy - 1, x1 - x0, y1 - cy + 1))
        if kind in ("Bloomery", "Blast Furnace", "Finery Forge", "Pattern Forge", "Bronze Foundry"):
            R(canvas, dark, (cx - 4, y0, 8, cy - y0))
            tall = 1 if kind == "Blast Furnace" else 0
            pygame.draw.circle(canvas, (255, 150 + 30 * tall, 60), (cx, y0 + 1), 3 + tall)
            R(canvas, (255, 140, 50), (x0 + 4, cy + 3, 8, 6))
        elif kind == "Blacksmith":
            R(canvas, (60, 60, 66), (cx - 8, cy - 5, 16, 5))
            R(canvas, (60, 60, 66), (cx - 3, cy, 6, 6))
        elif kind in ("Fletcher", "Bowyer Guild"):
            pygame.draw.arc(canvas, (210, 190, 140), (cx - 9, y0, 18, 22), -1.4, 1.4, 2)
            pygame.draw.line(canvas, (230, 230, 210), (cx - 9, y0 + 11), (cx + 9, y0 + 11), 1)
        else:
            pygame.draw.circle(canvas, light, (cx, cy + 2), 7, 2)
            R(canvas, dark, (x0, cy - 5, x1 - x0, 4))
    elif kind in ("Armory", "Master Armory"):
        R(canvas, col, (x0, cy - 4, x1 - x0, y1 - cy + 4))
        pygame.draw.circle(canvas, light, (cx, cy + 2), 8)
        pygame.draw.circle(canvas, edge, (cx, cy + 2), 8, 1)
        pygame.draw.line(canvas, edge, (cx - 5, cy - 3), (cx + 5, cy + 7), 2)
        pygame.draw.line(canvas, edge, (cx + 5, cy - 3), (cx - 5, cy + 7), 2)
        if kind == "Master Armory":
            _poly([(cx - 5, y0 + 2), (cx, y0 - 2), (cx + 5, y0 + 2)], COLORS["gold"])
    elif kind in ("Watchtower", "Gatehouse", "Walls"):
        if kind == "Watchtower":
            R(canvas, col, (cx - 6, y0 + 4, 12, y1 - y0 - 4))
            for k in range(3):
                R(canvas, dark, (cx - 7 + k * 5, y0, 4, 5))
        elif kind == "Gatehouse":
            R(canvas, col, (x0, y0 + 4, 10, y1 - y0 - 4))
            R(canvas, col, (x1 - 10, y0 + 4, 10, y1 - y0 - 4))
            R(canvas, col, (x0, y0 + 4, x1 - x0, 8))
            R(canvas, (25, 22, 20), (cx - 5, y0 + 12, 10, y1 - y0 - 12))
        else:
            for k in range(3):
                for m in range(2):
                    R(canvas, col if (k + m) % 2 else dark,
                      (x0 + k * ((x1 - x0) // 3), cy - 6 + m * 8, (x1 - x0) // 3 - 1, 7))
            for k in range(4):
                R(canvas, dark, (x0 + k * ((x1 - x0) // 4), cy - 11, 5, 5))
    elif kind == "Hospital":
        R(canvas, (214, 214, 206), (x0, cy - 5, x1 - x0, y1 - cy + 5))
        R(canvas, (200, 50, 50), (cx - 2, cy - 2, 4, 12))
        R(canvas, (200, 50, 50), (cx - 6, cy + 2, 12, 4))
        _poly([(x0 - 1, cy - 5), (cx, y0), (x1 + 1, cy - 5)], (170, 170, 176))
    elif kind == "Tavern":
        R(canvas, (140, 98, 62), (x0, cy - 3, x1 - x0, y1 - cy + 3))
        _poly([(x0 - 1, cy - 3), (cx, y0 + 1), (x1 + 1, cy - 3)], (110, 60, 46))
        R(canvas, (240, 200, 90), (x0 + 4, cy + 1, 5, 5))
        R(canvas, (220, 190, 60), (x1 - 12, cy + 2, 6, 7))
        R(canvas, (250, 250, 240), (x1 - 12, cy + 1, 6, 2))
    elif kind in ("Lumber Camp", "Mine", "Training Grounds"):
        if kind == "Lumber Camp":
            for k in range(3):
                pygame.draw.ellipse(canvas, (150, 105, 62), (x0 + k * 9, y1 - 11, 14, 10))
                pygame.draw.ellipse(canvas, (200, 160, 110), (x0 + k * 9 + 8, y1 - 10, 5, 8))
            for k in range(2):
                pygame.draw.ellipse(canvas, (150, 105, 62), (x0 + 5 + k * 9, y1 - 20, 14, 10))
            pygame.draw.line(canvas, (90, 60, 35), (x1 - 4, y0 + 2), (x1 - 12, cy + 2), 2)
            _poly([(x1 - 14, y0 + 1), (x1 - 4, y0 + 1), (x1 - 8, y0 + 8)], (190, 190, 195))
        elif kind == "Mine":
            _poly([(x0, y1), (x0 + 4, cy - 4), (x1 - 4, cy - 4), (x1, y1)], (110, 105, 100))
            R(canvas, (30, 28, 26), (cx - 8, cy, 16, y1 - cy))
            R(canvas, (140, 100, 60), (cx - 10, cy - 2, 3, y1 - cy + 2))
            R(canvas, (140, 100, 60), (cx + 7, cy - 2, 3, y1 - cy + 2))
            R(canvas, (140, 100, 60), (cx - 10, cy - 4, 20, 3))
            pygame.draw.circle(canvas, (200, 180, 90), (x1 - 3, y0 + 4), 3)
        else:
            R(canvas, (120, 85, 50), (cx - 2, y0 + 4, 4, y1 - y0 - 4))
            pygame.draw.circle(canvas, (200, 170, 110), (cx, y0 + 7), 5)
            R(canvas, (200, 170, 110), (cx - 9, y0 + 12, 18, 4))
            pygame.draw.line(canvas, (225, 225, 230), (x0, y1 - 2), (x0 + 12, cy + 2), 2)
            pygame.draw.line(canvas, (225, 225, 230), (x1, y1 - 2), (x1 - 12, cy + 2), 2)
    elif kind in ("Recruiting Office", "Command Post"):
        R(canvas, (170, 140, 96), (x0 + 2, cy - 2, x1 - x0 - 4, y1 - cy + 2))
        _poly([(x0 - 1, cy - 2), (cx, y0 + 3), (x1 + 1, cy - 2)], (200, 70, 60) if kind == "Recruiting Office" else (70, 110, 190))
        pygame.draw.line(canvas, (230, 230, 220), (cx, y0 + 3), (cx, y0 - 5), 2)
        _poly([(cx, y0 - 5), (cx + 9, y0 - 2), (cx, y0 + 1)], COLORS["gold"])
        R(canvas, dark, (cx - 3, cy + 3, 6, y1 - cy - 3))
    elif kind == "Trade Post":
        R(canvas, (150, 112, 70), (x0, cy + 2, x1 - x0, y1 - cy - 2))
        for k in range(4):
            R(canvas, (200, 70, 60) if k % 2 == 0 else (235, 225, 200),
              (x0 + k * ((x1 - x0) // 4), cy - 4, (x1 - x0) // 4 + 1, 6))
        pygame.draw.circle(canvas, COLORS["gold"], (cx, y1 - 5), 3)
        R(canvas, dark, (x0 + 2, y0 + 2, 3, 10))
    elif kind in ("Town Hall", "Market", "Keep"):
        if kind == "Keep":
            R(canvas, col, (x0 + 6, cy - 6, x1 - x0 - 12, y1 - cy + 6))
            for ox in (x0, x1 - 10):
                R(canvas, dark, (ox, y0 + 4, 10, y1 - y0 - 4))
                R(canvas, col, (ox - 1, y0 + 1, 3, 4))
                R(canvas, col, (ox + 4, y0 + 1, 3, 4))
            pygame.draw.line(canvas, edge, (cx, y0 - 1), (cx, cy - 6), 2)
            _poly([(cx, y0 - 1), (cx + 10, y0 + 2), (cx, y0 + 5)], COLORS["gold"])
        elif kind == "Town Hall":
            R(canvas, col, (x0, cy - 2, x1 - x0, y1 - cy + 2))
            _poly([(x0 - 1, cy - 2), (cx, y0), (x1 + 1, cy - 2)], light)
            for k in range(3):
                R(canvas, dark, (x0 + 3 + k * 9, cy + 1, 4, y1 - cy - 1))
        else:
            for k in range(4):
                R(canvas, (210, 80, 70) if k % 2 == 0 else (235, 225, 200),
                  (x0 + k * ((x1 - x0) // 4), cy - 6, (x1 - x0) // 4 + 1, 7))
            R(canvas, dark, (x0 + 2, cy + 1, 3, y1 - cy - 1))
            R(canvas, dark, (x1 - 5, cy + 1, 3, y1 - cy - 1))
            pygame.draw.circle(canvas, COLORS["gold"], (cx, cy + 8), 4)
    else:
        R(canvas, col, (x0, y0, x1 - x0, y1 - y0))

def draw_tile_building(r, t):
    kind = t["kind"]
    building = t["build_left"] > 0
    color = building_color(kind)
    pygame.draw.rect(canvas, shade(COLORS["darkgrass"], 1.15), r.inflate(-4, -4), border_radius=4)
    if building:
        pygame.draw.rect(canvas, (95, 85, 65), r.inflate(-12, -10), border_radius=4)
        pygame.draw.line(canvas, (150, 120, 80), (r.x + 10, r.bottom - 12), (r.right - 10, r.y + 10), 3)
        pygame.draw.line(canvas, (150, 120, 80), (r.x + 10, r.y + 10), (r.right - 10, r.bottom - 12), 3)
    else:
        draw_building_icon(kind, r, color)
        if t["condition"] < 30:
            pygame.draw.rect(canvas, (190, 80, 60), r.inflate(-4, -4), 2, border_radius=4)
    draw_text(building_abbr(kind), r.x + 3, r.y + 2, COLORS["white"], TINY)
    if building or t["upgrade_left"] > 0:
        total = t["build_total"] if building else t["upgrade_total"]
        left = t["build_left"] if building else t["upgrade_left"]
        frac = clamp(1 - left / max(1.0, total), 0, 1)
        bar = pygame.Rect(r.x + 6, r.bottom - 9, r.w - 12, 5)
        pygame.draw.rect(canvas, (20, 20, 18), bar)
        pygame.draw.rect(canvas, COLORS["gold"] if building else COLORS["blue"],
                         (bar.x, bar.y, int(bar.w * frac), bar.h))
    elif t["level"] > 1:
        draw_text("L" + str(t["level"]), r.right - 20, r.y + 3, COLORS["gold"], TINY)

def dropdown_rect(x, y):
    w, h = 262, 258
    r = pygame.Rect(TILE_GX + x * TILE_PX + TILE_W + 6, TILE_GY + y * TILE_PY, w, h)
    if r.right > LOGICAL_W - 4:
        r.x = TILE_GX + x * TILE_PX - w - 6
    r.y = int(clamp(r.y, 56, LOGICAL_H - h - 8))
    return r

inspect_kind = None

def draw_inspect_card(r, kind):
    info = BUILDINGS[kind]
    draw_text(kind, r.x + 8, r.y + 72, COLORS["gold"], SMALL)
    y = r.y + 94
    for line in wrap_text(info["desc"], 38)[:3]:
        draw_text(line, r.x + 8, y, COLORS["white"], TINY)
        y += 14
    y += 4
    draw_text("Cost: " + cost_text(info["cost"])[:36], r.x + 8, y, COLORS["gold"], TINY)
    y += 15
    miss = missing_text(info["cost"]) if not can_pay(info["cost"]) else ""
    if miss:
        draw_text(miss[:44], r.x + 8, y, (230, 120, 100), TINY)
    y += 15
    draw_text(f"Build time {info['time']}s   Max level {info['max']}", r.x + 8, y, COLORS["white"], TINY)
    y += 15
    lim = info.get("limit")
    draw_text(f"You have {count_kind(kind)}" + (f" of {lim} allowed" if lim else "") + f"   Type: {info['cat']}",
              r.x + 8, y, COLORS["grey"], TINY)
    y += 15
    if info["max"] > 1:
        draw_text("Upgrade L2: " + cost_text(upgrade_cost(kind, 1))[:30], r.x + 8, y, COLORS["grey"], TINY)
    limited = lim is not None and count_kind(kind) >= lim
    ok = can_pay(info["cost"]) and not limited
    button("CONSTRUCT_" + kind, "AT LIMIT" if limited else "BUILD IT", r.x + 8, r.bottom - 40, 120, 30,
           COLORS["green"] if ok else (90, 60, 50), TINY)
    button("INSPECT_BACK", "BACK", r.right - 98, r.bottom - 40, 90, 30, COLORS["panel2"], TINY)

def draw_dropdown_empty(x, y, r):
    global dd_scroll
    panel(r, (30, 30, 25))
    pygame.draw.rect(canvas, COLORS["gold"], r, 2, border_radius=8)
    draw_text(f"Tile ({x + 1}, {y + 1}) - Empty", r.x + 8, r.y + 8, COLORS["gold"], TINY)
    button("DD_UP", "UP", r.right - 110, r.y + 4, 34, 22, f=TINY)
    button("DD_DN", "DN", r.right - 72, r.y + 4, 34, 22, f=TINY)
    button("DD_CLOSE", "X", r.right - 34, r.y + 4, 28, 22, COLORS["red"], f=TINY)
    draw_text("Choose construction", r.x + 8, r.y + 28, COLORS["white"], TINY)
    for i, cat in enumerate(CATEGORIES):
        button("DD_CAT_" + str(i), CAT_SHORT[cat], r.x + 6 + i * 42, r.y + 44, 40, 22,
               COLORS["green"] if i == dd_cat else COLORS["panel2"], TINY)
    if inspect_kind in BUILDINGS:
        draw_inspect_card(r, inspect_kind)
        return
    kinds = [k for k, v in BUILDINGS.items() if v["cat"] == CATEGORIES[dd_cat]]
    dd_scroll = int(clamp(dd_scroll, 0, max(0, len(kinds) - 5)))
    for i, kind in enumerate(kinds[dd_scroll:dd_scroll + 5]):
        ry = r.y + 72 + i * 36
        info = BUILDINGS[kind]
        button("INSPECT_" + kind, "", r.x + 4, ry - 2, r.w - 76, 34, (30, 30, 25))
        draw_text(kind + "  (tap: details)", r.x + 8, ry, COLORS["white"], SMALL)
        draw_text(cost_text(info["cost"])[:34], r.x + 8, ry + 17, COLORS["grey"], TINY)
        limited = "limit" in info and count_kind(kind) >= info["limit"]
        ok = can_pay(info["cost"]) and not limited
        button("CONSTRUCT_" + kind, "MAX" if limited else "BUILD",
               r.right - 64, ry + 2, 56, 28,
               COLORS["green"] if ok else (90, 60, 50), TINY)
    if len(kinds) > 5:
        draw_text(f"{dd_scroll + 1}-{min(len(kinds), dd_scroll + 5)} of {len(kinds)}",
                  r.x + 8, r.bottom - 16, COLORS["grey"], TINY)

def draw_dropdown_building(x, y, r):
    t = settlement[y][x]
    kind = t["kind"]
    info = BUILDINGS.get(kind)
    panel(r, (30, 30, 25))
    pygame.draw.rect(canvas, COLORS["gold"], r, 2, border_radius=8)
    draw_text(f"{kind}  (Lv {t['level']})", r.x + 8, r.y + 6, COLORS["gold"], SMALL)
    button("DD_CLOSE", "X", r.right - 34, r.y + 4, 28, 22, COLORS["red"], f=TINY)
    draw_text(f"Tile ({x + 1}, {y + 1})   Condition: {int(t['condition'])}%",
              r.x + 8, r.y + 30, COLORS["white"], TINY)
    desc = info["desc"] if info else "Your seat of power. It cannot be demolished."
    for i, line in enumerate(wrap_text(desc, 40)[:3]):
        draw_text(line, r.x + 8, r.y + 48 + i * 14, COLORS["grey"], TINY)
    if t["build_left"] > 0:
        draw_text(f"Under construction: {int(t['build_left'])}s left", r.x + 8, r.y + 98,
                  COLORS["gold"], TINY)
    elif t["upgrade_left"] > 0:
        draw_text(f"Upgrading: {int(t['upgrade_left'])}s left", r.x + 8, r.y + 98,
                  COLORS["gold"], TINY)
    elif t["condition"] < 30:
        draw_text("Too damaged to function - repair it!", r.x + 8, r.y + 98,
                  (230, 110, 90), TINY)
    if info and kind != "Keep":
        if t["level"] < info["max"]:
            cost = upgrade_cost(kind, t["level"])
            draw_text("Upgrade: " + cost_text(cost)[:34], r.x + 8, r.y + 120,
                      COLORS["white"], TINY)
            button("UPG_BLD", f"UPGRADE TO LV {t['level'] + 1}", r.x + 8, r.y + 138,
                   r.w - 16, 28, COLORS["green"] if can_pay(cost) else (90, 60, 50), TINY)
        elif info["max"] > 1:
            draw_text("Maximum level reached.", r.x + 8, r.y + 120, COLORS["grey"], TINY)
        rcost = {"Wood": 10 + 5 * t["level"], "Stone": 10}
        button("FIX_BLD", "REPAIR  " + cost_text(rcost), r.x + 8, r.y + 172, r.w - 16, 28,
               COLORS["panel2"] if t["condition"] < 100 else (50, 50, 45), TINY)
        button("DEMO_BLD", "CONFIRM DEMOLISH?" if demolish_confirm else "DEMOLISH (50% refund)",
               r.x + 8, r.y + 206, r.w - 16, 28,
               COLORS["red"] if demolish_confirm else (110, 60, 50), TINY)

def draw_kingdom():
    kingdom_ground()
    draw_topbar()
    pygame.draw.rect(canvas, (20, 40, 24), (10, 60, 262, 28), border_radius=8)
    draw_text("VALORIA - SETTLEMENT", 18, 66, COLORS["gold"])
    for y in range(SET_H):
        for x in range(SET_W):
            r = tile_rect(x, y)
            pygame.draw.rect(canvas, COLORS["darkgrass"], r)
            pygame.draw.rect(canvas, (111, 130, 83), r, 1)
            if (x, y) in roads:
                pygame.draw.rect(canvas, COLORS["road"], r.inflate(-8, -8))
            t = settlement[y][x]
            if t:
                draw_tile_building(r, t)
            elif (x, y) not in roads:
                draw_tile_decor(r, x, y)
            if sel_tile == (x, y):
                pygame.draw.rect(canvas, COLORS["gold"], r, 3)
    # Commander marker moves independently around the settlement.
    cx = TILE_GX + int(commander_pos[0] * TILE_PX + TILE_W / 2)
    cy = TILE_GY + int(commander_pos[1] * TILE_PY + TILE_H / 2)
    pygame.draw.circle(canvas, cmd_color() or COLORS["gold"], (cx, cy), 8)
    pygame.draw.circle(canvas, COLORS["gold"], (cx, cy), 8, 2)
    pygame.draw.circle(canvas, SKIN_TONES[cmd_look()["skin"]], (cx, cy - 10), 5)
    pygame.draw.circle(canvas, HAIR_TONES[cmd_look()["hair"]], (cx, cy - 12), 4, 2)
    # Right side management panel.
    panel((800, 75, 150, 440))
    draw_text("SETTLEMENT", 812, 88, COLORS["gold"], SMALL)
    lines = [f"People {population}/{population_cap}",
             f"Army {army_total()}/{troop_capacity}",
             f"Houses {buildings['House']}  Farms {buildings['Farm']}",
             f"Barracks {buildings['Barracks']}",
             f"Workshops {buildings['Workshop']}",
             f"Armory {buildings['Armory']}"]
    for i, line in enumerate(lines):
        draw_text(line, 812, 118 + i * 21, f=TINY)
    jobs = sum(1 for row in settlement for t in row
               if t and (t["build_left"] > 0 or t["upgrade_left"] > 0))
    draw_text(f"Construction jobs: {jobs}", 812, 252, COLORS["gold"], TINY)
    draw_text(f"Commander L{commander['level']}", 812, 272, COLORS["gold"], TINY)
    for i, line in enumerate(wrap_text("Tap an empty tile to open the construction menu. "
                                       "Tap a building to inspect, upgrade or demolish it.", 20)):
        draw_text(line, 812, 308 + i * 15, COLORS["grey"], TINY)
    draw_text("Pop. cap: Houses/Manors", 812, 430, COLORS["grey"], TINY)
    draw_text("Army cap: Barracks", 812, 446, COLORS["grey"], TINY)
    draw_text(f"Drill cap: Rank {training_cap}", 812, 462, COLORS["grey"], TINY)
    if sel_tile:
        x, y = sel_tile
        r = dropdown_rect(x, y)
        blockers.append(r)
        if settlement[y][x] is None:
            draw_dropdown_empty(x, y, r)
        else:
            draw_dropdown_building(x, y, r)
    else:
        pygame.draw.rect(canvas, (20, 40, 24), (20, 538, 170, 22), border_radius=6)
        draw_text("Tap a tile to begin.", 28, 541, COLORS["white"], TINY)
    if settings["graphics"] != "LOW":
        kingdom_life()

# -------------------- DRAW: RECRUITMENT ---------------------

def draw_recruitment():
    canvas.fill((46, 49, 42))
    draw_topbar()
    draw_text("RECRUITMENT & DRILL", 22, 62, COLORS["gold"])
    draw_text(f"Available population: {available_population()}     "
              f"Troop capacity: {army_total()}/{troop_capacity}     "
              f"Training cap: Rank {training_cap} ({RANK_SHORT[training_cap]})",
              250, 66, COLORS["white"], SMALL)
    for i, unit in enumerate(["Infantry", "Archers", "Spearmen", "Cavalry"]):
        info = RECRUIT[unit]
        x, y = 14 + i * 236, 96
        panel((x, y, 226, 286))
        draw_text(unit.upper(), x + 12, y + 8, COLORS["gold"], FONT)
        draw_text(info["tag"], x + 12, y + 32, COLORS["grey"], TINY)
        for j, line in enumerate(wrap_text(info["desc"], 30)[:2]):
            draw_text(line, x + 12, y + 48 + j * 14, COLORS["white"], TINY)
        g, f = info["cost"]
        draw_text(f"Cost: {g} gold, {f} food (Rank 1)", x + 12, y + 80, COLORS["white"], TINY)
        ok = recruit_unlocked(unit)
        draw_text("Needs: " + info["needs"] + (" - OK" if ok else " - MISSING"),
                  x + 12, y + 96, COLORS["green"] if ok else (230, 110, 90), TINY)
        draw_text(f"In army: {army[unit]}   Avg rank {avg_rank(unit):.1f}", x + 12, y + 116,
                  COLORS["white"], SMALL)
        for j, line in enumerate(wrap_text(rank_text(unit), 32)[:2]):
            draw_text(line, x + 12, y + 140 + j * 14, COLORS["grey"], TINY)
        col = COLORS["green"] if ok else (90, 60, 50)
        button("RECRUIT_" + unit + "_1", "RECRUIT x1", x + 12, y + 178, 98, 32, col, TINY)
        button("RECRUIT_" + unit + "_5", "RECRUIT x5", x + 116, y + 178, 98, 32, col, TINY)
        dcol = COLORS["blue"] if training_cap >= 2 else (70, 70, 65)
        button("DRILL_" + unit + "_1", "DRILL x1", x + 12, y + 216, 98, 32, dcol, TINY)
        button("DRILL_" + unit + "_5", "DRILL x5", x + 116, y + 216, 98, 32, dcol, TINY)
        tg = recruit_targets.get(unit, 0)
        button("AUTOREC_" + unit, f"AUTO-HIRE: keep {tg}" if tg else "AUTO-HIRE: off", x + 12, y + 254, 202, 28,
               COLORS["blue"] if tg else COLORS["panel2"], TINY)
    panel((14, 392, 932, 158))
    draw_text("ARMY ROSTER", 28, 400, COLORS["gold"], SMALL)
    draw_text(f"Total soldiers: {army_total()}   Army strength: {army_strength()}",
              28, 422, COLORS["white"], SMALL)
    ks = kit_summary()
    draw_text(f"Kit issued:  armor {ks['armor']}/{ks['n']}   "
              f"helmets {ks['helm']}/{ks['n']}   shields {ks['shield']}/{ks['n']}   "
              f"weapons {ks['weapon']}/{ks['n']}", 28, 446, COLORS["white"], TINY)
    draw_text(f"Population {population}/{population_cap}   Gold {resources['Gold']}   "
              f"Food {resources['Food']}   Capacity left {capacity_left()}",
              28, 466, COLORS["white"], TINY)
    draw_text("Ranks 6-8 cannot be drilled: survivors earn them in battle. Next drill building: "
              + (next_training_building() if training_cap < 5 else "none (maximum)"),
              28, 486, COLORS["grey"], TINY)
    ro = blevels["Recruiting Office"]
    draw_text("Recruiting Office L%d: hires up to %d per kind every %ds to reach each AUTO-HIRE number." % (ro, 2 * ro, max(3, 12 - 3 * ro))
              if ro else "Build a Recruiting Office (Military) so AUTO-HIRE can keep your armies at the numbers you set.",
              28, 506, (190, 215, 235), TINY)
    draw_text("Drill costs 6 gold x rank + 2 food per soldier.", 28, 524, COLORS["grey"], TINY)
    button("EMUSTER", "EMERGENCY MUSTER (+5 militia, 5 food each)", 560, 418, 370, 34,
           (110, 80, 50), TINY)
    draw_text("Militia are Rank 0: untrained and quick to flee.", 560, 458, COLORS["grey"], TINY)

# -------------------- DRAW: ARMORY --------------------------

armory_tab = "Inventory"
armory_tabs = ["Inventory", "Craft", "Trade", "Repairs", "Salvage", "Quotas"]
armory_scroll = 0
craft_scroll = 0
market_scroll = 0
quota_targets = {"Iron Spear": 20, "Wicker Shield": 20, "Early Mail": 10}

def quota_choices():
    return [n for n in ITEMS if ITEMS[n][1] <= tech_tier and n not in quota_targets]

def quota_slots():
    return ["All"] + sorted(set(ITEMS[n][0] for n in ITEMS))

def draw_quota_dropdown():
    slots = quota_slots()
    slot = slots[quota_dd_slot % len(slots)]
    items = [n for n in ITEMS if n not in quota_targets and (slot == "All" or ITEMS[n][0] == slot)]
    items.sort(key=lambda n: (ITEMS[n][1], n))
    per = 18
    pages = max(1, (len(items) + per - 1) // per)
    page = min(quota_dd_page, pages - 1)
    pygame.draw.rect(canvas, (30, 32, 28), (150, 172, 760, 262), border_radius=8)
    pygame.draw.rect(canvas, COLORS["gold"], (150, 172, 760, 262), 2, border_radius=8)
    blockers.append(pygame.Rect(150, 172, 760, 262))
    for i, sname in enumerate(slots):
        button(f"QDD_SLOT_{i}", sname.upper(), 160 + i * 112, 180, 106, 28,
               COLORS["green"] if sname == slot else COLORS["panel2"], TINY)
    if not items:
        draw_text("Nothing left to add in this group.", 170, 250, COLORS["grey"], SMALL)
    for i, name in enumerate(items[page * per:(page + 1) * per]):
        cx, cy = 160 + (i % 3) * 248, 216 + (i // 3) * 34
        if ITEMS[name][1] <= tech_tier:
            button("QDD_PICK_" + name, f"{name[:22]}  T{ITEMS[name][1]}", cx, cy, 240, 30, f=TINY)
        else:
            button("QDD_LOCK_" + name, f"{name[:19]}  T{ITEMS[name][1]} (locked)", cx, cy, 240, 30,
                   (70, 70, 66), TINY)
    if pages > 1:
        button("QDD_PREV", "PREV", 700, 440, 80, 28, f=TINY)
        button("QDD_NEXT", "NEXT", 790, 440, 80, 28, f=TINY)
        draw_text(f"page {page + 1}/{pages}", 620, 446, COLORS["white"], TINY)

def draw_armory():
    global quota_dd
    if armory_tab != "Quotas":
        quota_dd = False
    canvas.fill((47, 48, 42))
    draw_topbar()
    draw_text("ROYAL ARMORY", 22, 66, COLORS["gold"])
    draw_text(f"Rack space: {used_capacity()}/{rack_capacity}", 690, 68, COLORS["white"], SMALL)
    for i, tab in enumerate(armory_tabs):
        button("ATAB_" + tab, tab, 12 + i * 155, 96, 145, 34,
               COLORS["green"] if armory_tab == tab else COLORS["panel2"], TINY)
    if armory_tab in ("Inventory", "Craft", "Trade"):
        button("A_UP", "UP", 892, 140, 56, 28, f=TINY)
        button("A_DN", "DN", 892, 174, 56, 28, f=TINY)
    if armory_tab == "Inventory":
        draw_text("ITEM", 30, 145, COLORS["gold"], SMALL)
        draw_text("COUNT", 500, 145, COLORS["gold"], SMALL)
        draw_text("CONDITION", 610, 145, COLORS["gold"], SMALL)
        entries = list(inventory.items())
        if not entries:
            draw_text("The Armory is empty. Craft or purchase equipment.", 35, 190, f=SMALL)
        for i, (name, entry) in enumerate(entries[armory_scroll:armory_scroll + 10]):
            y = 175 + i * 34
            color = COLORS["gold"] if selected_item == name else COLORS["white"]
            draw_text(name, 35, y, color, SMALL)
            draw_text(str(entry["count"]), 510, y, color, SMALL)
            draw_text(f"{average_condition(name)}%", 625, y, color, SMALL)
            if name in ITEMS:
                draw_text(f"~{export_price(name)}g", 672, y + 2, COLORS["gold"], TINY)
                button("SELL_" + name, "SELL", 812, y - 5, 72, 27, (110, 80, 50), TINY)
            button("SELITEM_" + name, "SELECT", 735, y - 5, 72, 27, f=TINY)
        if selected_item:
            draw_text("Selected: " + selected_item, 35, 525, COLORS["gold"], TINY)
        if price_event:
            draw_text(f"{price_event['text']} x{price_event['mult']}  ({int(price_event['left'])}s)",
                      35, 548, (240, 200, 90), TINY)
        draw_text("SELL exports one item at the shown export price.", 400, 525, COLORS["grey"], TINY)
    elif armory_tab == "Craft":
        draw_text("QUALITY: " + selected_quality, 25, 145, COLORS["gold"], SMALL)
        button("QUALITY", "CHANGE QUALITY", 250, 137, 160, 32)
        draw_text("PRODUCTION RECIPES", 25, 184, COLORS["gold"], SMALL)
        recipes = list(ITEMS.keys())
        for i, name in enumerate(recipes[craft_scroll:craft_scroll + 9]):
            y = 213 + i * 34
            slot, tier, workshop, cost, secs, metal = ITEMS[name]
            status = "READY" if tier <= tech_tier and workshop_available(workshop) else f"T{tier} / {workshop}"
            draw_text(f"{name}  [{status}]", 28, y, COLORS["white"], TINY)
            button("CRAFT_" + name, "MAKE", 770, y - 5, 110, 27, f=TINY)
        draw_text(f"Queue: {len(production_queue)} jobs", 25, 535, COLORS["gold"], TINY)
        for i, job in enumerate(production_queue[:3]):
            draw_text(f"{job['name']} {max(0, int(job['time']))}s", 300 + i * 190, 535, COLORS["white"], TINY)
    elif armory_tab == "Trade":
        draw_text("LOCAL MARKET / CARAVAN IMPORTS", 25, 145, COLORS["gold"], SMALL)
        for i, (name, price, tier) in enumerate(MARKET_ITEMS[market_scroll:market_scroll + 9]):
            y = 190 + i * 37
            draw_text(f"{name}  T{tier}  {price} gold", 30, y, COLORS["white"], SMALL)
            button("BUY_" + name, "BUY", 620, y - 5, 100, 28, f=TINY)
            button("IMPORT_" + name, "IMPORT", 735, y - 5, 110, 28, f=TINY)
    elif armory_tab == "Repairs":
        draw_text("DAMAGED EQUIPMENT", 25, 150, COLORS["gold"], SMALL)
        damaged = [(n, e) for n, e in inventory.items() if average_condition(n) < 100]
        if not damaged:
            draw_text("No damaged equipment requires repair.", 30, 200, f=SMALL)
        for i, (name, entry) in enumerate(damaged[:9]):
            y = 195 + i * 38
            draw_text(f"{name}  x{entry['count']}  {average_condition(name)}%", 30, y, COLORS["white"], SMALL)
            button("REPAIR_" + name, "REPAIR", 700, y - 5, 120, 28, f=TINY)
    elif armory_tab == "Salvage":
        draw_text("SHATTERED EQUIPMENT / SMELTING", 25, 150, COLORS["gold"], SMALL)
        if not smelt_queue:
            draw_text("No shattered items are waiting for salvage.", 30, 200, f=SMALL)
        for i, name in enumerate(smelt_queue[:8]):
            y = 195 + i * 38
            draw_text(name, 30, y, COLORS["white"], SMALL)
            button("SMELT_" + name, "SMELT", 700, y - 5, 120, 28, f=TINY)
    elif armory_tab == "Quotas":
        draw_text("AUTOMATIC PRODUCTION TARGETS", 25, 142, COLORS["gold"], SMALL)
        draw_text("Checked every 5 s. EXPORT keeps the target for your army and sells the surplus.",
                  25, 166, COLORS["white"], TINY)
        names = list(quota_targets.keys())
        for i, name in enumerate(names[quota_scroll:quota_scroll + 6]):
            y = 192 + i * 40
            current = inventory.get(name, {}).get("count", 0)
            draw_text(f"{name}: {current}/{quota_targets[name]}", 30, y + 4, COLORS["white"], SMALL)
            button("QSET_" + name, "SET", 360, y, 56, 30, COLORS["blue"], TINY)
            button("QDN_" + name, "-5", 422, y, 46, 30, f=TINY)
            button("QUP_" + name, "+5", 472, y, 46, 30, f=TINY)
            on = name in export_flags
            button("QEXP_" + name, "EXPORT ON" if on else "EXPORT OFF", 526, y, 110, 30,
                   COLORS["green"] if on else COLORS["panel2"], TINY)
            button("QDEL_" + name, "REMOVE", 644, y, 90, 30, (110, 60, 50), TINY)
        button("Q_SUP", "UP", 748, 192, 56, 30, f=TINY)
        button("Q_SDN", "DN", 748, 228, 56, 30, f=TINY)
        draw_text("ADD A QUOTA:", 30, 446, COLORS["gold"], SMALL)
        button("QDD_OPEN", ("CLOSE LIST" if quota_dd else "CHOOSE ITEM  \\/"), 190, 438, 250, 34,
               COLORS["blue"], TINY)
        draw_text(f"{len(quota_choices())} items available", 450, 448, COLORS["grey"], TINY)
        if quota_dd:
            draw_quota_dropdown()
    draw_text("Workshop jobs: " + str(len(production_queue)) +
              " | Shipments: " + str(len(trade_shipments)), 25, 575, COLORS["gold"], TINY)

# -------------------- DRAW: RESEARCH ------------------------

def draw_doctrine():
    canvas.fill((42, 45, 40))
    draw_topbar()
    draw_text("DOCTRINE: WEAPONS, ARMOR, TRAINING, TACTICS, COMMAND", 25, 64, COLORS["gold"])
    button("RES_VIEW_M", "METALLURGY", 700, 60, 120, 28, f=TINY)
    for si, (strand, nodes) in enumerate(DOCTRINE):
        y = 98 + si * 82
        draw_text(strand.upper(), 8, y + 30, COLORS["gold"], TINY)
        for i, (nid, nm, desc, cost) in enumerate(nodes):
            x = 8 + i * 238
            if i == 0:
                x += 0
            panel((x + 0, y, 232, 76))
            have = nid in doctrine
            op = doc_open(nid)
            col = COLORS["green"] if have else (COLORS["white"] if op else COLORS["grey"])
            draw_text(nm, x + 8, y + 4, col, TINY)
            draw_text(desc[:44], x + 8, y + 22, COLORS["grey"], TINY)
            if len(desc) > 44:
                draw_text(desc[44:88], x + 8, y + 36, COLORS["grey"], TINY)
            if have:
                draw_text("LEARNED", x + 8, y + 56, COLORS["green"], TINY)
            elif op:
                draw_text(cost_text(cost)[:24], x + 8, y + 56, COLORS["white"] if can_pay(cost) else COLORS["red"], TINY)
                button("DOC_" + nid, "LEARN", x + 168, y + 50, 58, 22, f=TINY)
            else:
                draw_text("needs previous node", x + 8, y + 56, COLORS["grey"], TINY)

def draw_research():
    if res_view == "DOCT":
        return draw_doctrine()
    canvas.fill((42, 45, 40))
    draw_topbar()
    button("RES_VIEW_D", "DOCTRINE", 700, 60, 120, 28, f=TINY)
    draw_text("METALLURGY & EQUIPMENT RESEARCH", 25, 68, COLORS["gold"])
    draw_text("Current tier: " + tech_names[tech_tier], 25, 108, COLORS["white"], SMALL)
    for i, name in enumerate(tech_names):
        x = 25 + (i % 3) * 305
        y = 160 + (i // 3) * 155
        panel((x, y, 275, 112))
        draw_text("TIER " + str(i + 1), x + 12, y + 10, COLORS["gold"], TINY)
        draw_text(name, x + 12, y + 32, COLORS["white"], SMALL)
        if i <= tech_tier:
            draw_text("UNLOCKED", x + 12, y + 62, COLORS["green"], TINY)
        elif i == tech_tier + 1:
            cost = tech_costs[i]
            draw_text(cost_text(cost)[:38], x + 12, y + 56, COLORS["white"], TINY)
            button("RESEARCH_TIER", "RESEARCH", x + 155, y + 78, 105, 28, f=TINY)
        else:
            draw_text("LOCKED - previous tier required", x + 12, y + 65, COLORS["grey"], TINY)
    draw_text("Research unlocks recipes; it does not supply equipment.", 25, 500, COLORS["gold"], SMALL)

# -------------------- DRAW: WORLD MAP -----------------------

MAP_GEOM = (316, 112, 62, 52, 4)          # x, y, tile w, tile h, gap

map_cam = {"z": 1.0, "ox": 0.0, "oy": 0.0}
MAP_VIEW = (316, 100, 644, 352)

def map_rect(x, y):
    mx, my, tw, th, gap = MAP_GEOM
    z = map_cam["z"]
    return pygame.Rect(int(mx + x * (tw + gap) * z + map_cam["ox"]), int(my + y * (th + gap) * z + map_cam["oy"]),
                       int(tw * z), int(th * z))

def clamp_map_cam():
    mx, my, tw, th, gap = MAP_GEOM
    z = clamp(map_cam["z"], 1.0, 2.5)
    map_cam["z"] = z
    W, H = MAP_W * (tw + gap) * z, MAP_H * (th + gap) * z
    map_cam["ox"] = clamp(map_cam["ox"], min(0.0, 640 - W), 0.0)
    map_cam["oy"] = clamp(map_cam["oy"], min(0.0, 340 - H), 0.0)

def zoom_map(f, cx=None, cy=None):
    # Zoom about a screen point (default: view centre).
    cx = 636 if cx is None else cx
    cy = 280 if cy is None else cy
    z0 = map_cam["z"]
    z1 = clamp(z0 * f, 1.0, 2.5)
    k = z1 / z0
    map_cam["ox"] = cx - 316 - (cx - 316 - map_cam["ox"]) * k
    map_cam["oy"] = cy - 112 - (cy - 112 - map_cam["oy"]) * k
    map_cam["z"] = z1
    clamp_map_cam()

def pan_map(dx, dy):
    map_cam["ox"] += dx
    map_cam["oy"] += dy
    clamp_map_cam()

def draw_settle_panel(tile):
    x, y = selected_tile
    s = tile.get("settle")
    draw_text("SETTLEMENT", 28, 244, COLORS["gold"], SMALL)
    if s is None:
        for i, k in enumerate(SETTLE_TYPES):
            button("STL_PICK_" + k, k.upper(), 28 + (i % 2) * 131, 266 + (i // 2) * 32, 124, 28,
                   COLORS["green"] if settle_pick == k else COLORS["panel2"], TINY)
        for j, line in enumerate(wrap_text(SETTLE_SHORT[settle_pick], 33)[:2]):
            draw_text(line, 28, 332 + j * 14, COLORS["grey"], TINY)
        button("STL_BUILD", "BUILD " + cost_text(settle_cost(settle_pick, 1))[:26], 28, 362, 255, 30,
               COLORS["blue"], TINY)
        return
    info = SETTLE_INFO[s["type"]]
    draw_text(f"{s['type']} level {s['level']}/{info['max']}", 28, 266, COLORS["white"], SMALL)
    for j, line in enumerate(wrap_text(SETTLE_SHORT[s["type"]], 33)[:2]):
        draw_text(line, 28, 288 + j * 14, COLORS["grey"], TINY)
    g = duty_count(tile_key("grd", x, y))
    draw_text(f"Guards {g}: settlement at {int(settle_manning(x, y) * 100)}% strength", 28, 322,
              COLORS["gold"] if g else COLORS["grey"], TINY)
    if s["level"] < info["max"]:
        button("STL_UP", "UPGRADE " + cost_text(settle_cost(s["type"], s["level"] + 1))[:22], 28, 346,
               175, 32, COLORS["green"], TINY)
    button("STL_RAZE", "RAZE", 208, 346, 75, 32, (130, 60, 50), TINY)

def draw_share_button():
    free = free_reserve()
    button("SHARE", f"SEND {attack_share}% OF ARMY ({int(free * attack_share / 100)} of {free} free)", 28, 352, 255, 32,
           COLORS["blue"] if attack_share < 100 else COLORS["panel2"], TINY)
    if active_battles():
        draw_text(f"{len(active_battles())} battle(s) running", 28, 388, COLORS["gold"], TINY)

def draw_world_map():
    canvas.fill((55, 68, 48))
    draw_topbar()
    draw_text("WORLD MAP", 25, 67, COLORS["gold"])
    clamp_map_cam()
    canvas.set_clip(pygame.Rect(*MAP_VIEW))
    draw_map_sea()
    for y in range(MAP_H):
        for x in range(MAP_W):
            tile = territories[y][x]
            r = map_rect(x, y)
            fac = "Realm" if tile["owner"] == 1 else tile["faction"]
            fcol = HOUSES.get(tile.get("house"), None) if fac == "Kingdom" else None
            draw_map_tile(r, tile, x, y)
            if (x, y) == CAPITAL:
                pygame.draw.polygon(canvas, COLORS["gold"],
                                    [(r.centerx, r.y + 4), (r.centerx + 7, r.y + 16),
                                     (r.centerx - 7, r.y + 16)])
            elif tile.get("cap") is not None and mp["on"]:
                pygame.draw.polygon(canvas, (235, 90, 70),
                                    [(r.centerx, r.y + 4), (r.centerx + 7, r.y + 16),
                                     (r.centerx - 7, r.y + 16)])
                if tile["owner"] == 2 and mp_rel(mp["slot"], tile.get("pl", -1)) == "WAR":
                    pygame.draw.rect(canvas, (235, 60, 40), r, 2, border_radius=5)
            if tile["owner"] == 1 and tile["raid"] > 0:
                pygame.draw.rect(canvas, (230, 60, 40), r, 3, border_radius=5)
                draw_text("!", r.right - 12, r.y + 3, (255, 230, 120), SMALL)
            elif selected_tile == (x, y):
                pass
            draw_map_glyph(r, tile, x, y)
            draw_settle_icon(r, tile, pygame.time.get_ticks())
            draw_map_layer_info(r, tile, x, y)
            draw_text(tile["name"][:8], r.x + 3, r.y + 20, COLORS["white"], TINY)
            if tile["owner"] != 1:
                draw_text(f"S{tile['strength']}", r.x + 3, r.y + 34, (235, 220, 170), TINY)
            elif (x, y) != CAPITAL:
                draw_text(f"{int(sum(tile['stock'].values()))}", r.x + 3, r.y + 34,
                          (235, 220, 170), TINY)
            if selected_tile == (x, y):
                pygame.draw.rect(canvas, COLORS["gold"], r, 3, border_radius=5)
    draw_map_roads()
    for cv in convoys:
        i = cv["i"]
        if i + 1 >= len(cv["path"]):
            continue
        f = min(1.0, cv["t"] / STEP_T)
        a, b2 = map_rect(*cv["path"][i]), map_rect(*cv["path"][i + 1])
        px = a.centerx + (b2.centerx - a.centerx) * f
        py = a.centery + (b2.centery - a.centery) * f
        pygame.draw.rect(canvas, (250, 235, 120), (int(px) - 4, int(py) - 4, 9, 9))
        pygame.draw.rect(canvas, (40, 30, 10), (int(px) - 4, int(py) - 4, 9, 9), 1)
        if duty_count(esc_duty(cv)):
            pygame.draw.circle(canvas, (90, 150, 255), (int(px), int(py) - 8), 3)
    draw_map_legions(pygame.time.get_ticks())
    draw_ping_marks()
    canvas.set_clip(None)
    draw_map_layer_buttons()
    tile = territories[selected_tile[1]][selected_tile[0]]
    panel((14, 104, 292, 340))
    draw_text(tile["name"], 28, 112, COLORS["gold"], SMALL)
    button("TERR_OPEN", "DETAILS", 214, 108, 82, 24, COLORS["blue"], TINY)
    owner = "Your Realm" if tile["owner"] == 1 else (tile.get("house") or tile["faction"])
    draw_text("Held by: " + owner, 28, 134, f=SMALL)
    if tile["owner"] != 1:
        style = FACTION_STYLE.get(tile["faction"], FACTION_STYLE["Kingdom"])
        draw_text("Strength: " + str(tile["strength"]), 28, 156, f=SMALL)
        draw_text("Troops: ~" + str(enemy_force_size(tile)) + "   Rank ~"
                  + str(int(clamp(round(tile["strength"] / 9.0 + style["rank"]), 0, 7))),
                  28, 178, f=SMALL)
        draw_text("Capture: " + str(int(tile["gold"] * 1.5 * style["loot"])) + " gold, "
                  + str(tile["food"]) + " food", 28, 200, f=SMALL)
        mix = style["mix"]
        draw_text("Fields " + "/".join(f"{int(m * 100)}" for m in mix)
                  + " % inf/spr/arc/cav", 28, 222, COLORS["grey"], TINY)
        draw_text("Adjacent: " + str(adjacent_to_kingdom(*selected_tile)), 28, 238, f=SMALL)
        draw_text(f"Your army: {army_total()} soldiers", 28, 262, COLORS["gold"], SMALL)
        button("CONQUER", "LAUNCH BATTLE", 28, 292, 255, 38, COLORS["red"])
        draw_share_button()
    else:
        draw_text(f"Rent yield: {tile['gold']} gold, {tile['food']} food", 28, 156, f=SMALL)
        if selected_tile == CAPITAL:
            draw_text("Capital: all convoys head here.", 28, 180, COLORS["grey"], SMALL)
        else:
            st = tile["stock"]
            draw_text("Stock: " + " ".join(f"{k[:2]}{int(v)}" for k, v in st.items()), 28, 180,
                      COLORS["white"], TINY)
            path = owned_path(*selected_tile) if tile["raid"] <= 0 else None
            draw_text("Route: " + ("connected, " + str(len(path) - 1) + " steps" if path
                                   else "BLOCKED / not connected"), 28, 200,
                      COLORS["green"] if path else (230, 110, 90), SMALL)
            draw_text(f"Ambush risk: {int(route_risk(*selected_tile, escort_level) * 100)}% "
                      f"per step", 28, 222, COLORS["white"], TINY)
        if tile["raid"] > 0:
            draw_text(f"{tile['raid_house'] if tile.get('invade') else tile['raid_faction']} "
                      f"{'army' if tile.get('invade') else 'raiders'} (S{tile['raid_strength']}) "
                      f"{int(tile['raid'])}s", 28, 244, (230, 110, 90), SMALL)
            if tile.get("invade"):
                button("RELIEVE", "DEFEND THE LAND (BATTLE)", 28, 270, 255, 36, COLORS["red"])
            else:
                button("RELIEVE", "BREAK BLOCKADE (BATTLE)", 28, 270, 255, 36, COLORS["red"])
                button("BRIBE", f"BRIBE RAIDERS {bribe_cost(tile)}g", 28, 312, 255, 34,
                       COLORS["panel2"])
            draw_share_button()
        elif selected_tile != CAPITAL:
            draw_settle_panel(tile)
    T = player_tactics()
    draw_text(f"{commander['name']}: level {commander['level']} ({tactics_label(T)} tactics)",
              28, 402, COLORS["gold"], TINY)
    draw_text(f"Last plan: {selected_strategy}   XP {commander['xp']}/{3 * commander['level']}",
              28, 420, COLORS["grey"], TINY)
    if not draw_map_leg_card():
        panel((316, 462, 626, 124))
        draw_text("SUPPLY LOG", 326, 468, COLORS["gold"], SMALL)
        for i, line in enumerate(event_log[-5:]):
            draw_text(line[:92], 326, 490 + i * 18, COLORS["white"], TINY)
    draw_text(f"Convoys on the road: {len(convoys)}   Raided lands: {raided_count()}", 14, 456,
              COLORS["grey"], TINY)
    legend_x = 14
    for name in ("Realm", "Kingdom", "Bandits", "Tribes", "Free Folk"):
        pygame.draw.rect(canvas, FACTION_COLORS[name], (legend_x, 476, 12, 12))
        draw_text(name, legend_x + 15, 475, COLORS["white"], TINY)
        legend_x += 14 + len(name) * 7 + 12 if name != "Free Folk" else 0

# -------------------- 5.2 ART: rank badges, environment, effects, map glyphs ----

RANK_COL = {1: (176, 120, 70), 2: (196, 200, 206), 3: (236, 200, 90)}

def draw_rank_badge(cx, cy, rank, s=5):
    # 1-3 chevrons (bronze/silver/gold), 4-6 stars, 7 crown, 8 crown in a gold ring.
    if rank <= 0:
        return
    s = max(2, int(s))
    if rank <= 3:
        c = RANK_COL[rank]
        for k in range(rank):
            y = cy + k * max(2, s // 2) - (rank - 1) * max(1, s // 4)
            pygame.draw.lines(canvas, c, False, [(cx - s, y + s // 2), (cx, y - s // 2), (cx + s, y + s // 2)],
                              max(1, s // 3))
    elif rank <= 6:
        n = rank - 3
        for k in range(n):
            x = cx + int((k - (n - 1) / 2.0) * (s * 1.6))
            pts = []
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5
                rr = s * 0.8 if i % 2 == 0 else s * 0.35
                pts.append((x + math.cos(a) * rr, cy + math.sin(a) * rr))
            pygame.draw.polygon(canvas, COLORS["gold"], pts)
    else:
        g = COLORS["gold"]
        pts = [(cx - s, cy + s * 0.5), (cx - s, cy - s * 0.6), (cx - s * 0.5, cy), (cx, cy - s * 0.9),
               (cx + s * 0.5, cy), (cx + s, cy - s * 0.6), (cx + s, cy + s * 0.5)]
        pygame.draw.polygon(canvas, g, pts)
        pygame.draw.polygon(canvas, (90, 70, 20), pts, 1)
        if rank >= 8:
            pygame.draw.circle(canvas, (255, 230, 140), (cx, cy), int(s * 1.5), 1)

def draw_env(b, low):
    env = b.get("env")
    if not env:
        return
    z = cam["zoom"]
    lo, hi = FIELD.left - 30, FIELD.right + 30
    draw_structs(env, low)
    for (px, py, pr) in env_vis(env, "ponds"):
        sx, sy = w2s(px, py)
        pygame.draw.ellipse(canvas, (58, 92, 112),
                            (int(sx - pr * z), int(sy - pr * 0.6 * z), int(pr * 2 * z), int(pr * 1.2 * z)))
    if not low:
        for (px, py) in env_vis(env, "tufts"):
            sx, sy = w2s(px, py)
            if sx < lo or sx > hi or sy < FIELD.top - 10 or sy > FIELD.bottom + 10:
                continue
            x, y = int(sx), int(sy)
            sw_ = int(math.sin(pygame.time.get_ticks() / 500.0 + px * 0.06) * 2)
            pygame.draw.line(canvas, (62, 96, 48), (x, y), (x - 2 + sw_, y - max(2, int(4 * z))), 1)
            pygame.draw.line(canvas, (62, 96, 48), (x, y), (x + 2 + sw_, y - max(2, int(4 * z))), 1)
        for (px, py, pr) in env_vis(env, "rocks"):
            sx, sy = w2s(px, py)
            r = max(2, int(pr * z))
            pygame.draw.ellipse(canvas, (62, 80, 52), (int(sx - r), int(sy), r * 2, max(2, r // 2 + 1)))
            pygame.draw.circle(canvas, (118, 118, 110), (int(sx), int(sy)), r)
            pygame.draw.circle(canvas, (150, 150, 142), (int(sx - r // 3), int(sy - r // 3)), max(1, r // 3))
        for (px, py, pr) in env_vis(env, "bushes"):
            sx, sy = w2s(px, py)
            r = max(2, int(pr * z))
            pygame.draw.circle(canvas, (52, 88, 46), (int(sx), int(sy)), r)
            pygame.draw.circle(canvas, (70, 110, 58), (int(sx - r // 3), int(sy - r // 3)), max(1, r // 2))
    else:
        for (px, py, pr) in env["rocks"][:8]:
            sx, sy = w2s(px, py)
            pygame.draw.circle(canvas, (115, 115, 108), (int(sx), int(sy)), max(2, int(pr * z)))
    trees = env["trees"][:18] if low else env_vis(env, "trees")
    for (px, py, pr, v) in trees:
        sx, sy = w2s(px, py)
        if sx < lo or sx > hi or sy < FIELD.top - 40 or sy > FIELD.bottom + 40:
            continue
        r = max(3, int(pr * z))
        x, y = int(sx), int(sy)
        if low:
            pygame.draw.circle(canvas, (45, 80, 45), (x, y), r)
            continue
        pygame.draw.ellipse(canvas, (56, 78, 46), (x - r, y - r // 4, r * 2, max(2, r // 2)))
        pygame.draw.rect(canvas, (86, 62, 40), (x - max(1, r // 5), y - r // 2, max(2, r // 3), r // 2 + 2))
        gcol = (40 + int(14 * v), 82 + int(18 * v), 42)
        pygame.draw.circle(canvas, shade(gcol, 0.8), (x, y - r), r)
        tsw = int(math.sin(pygame.time.get_ticks() / 900.0 + px * 0.05) * max(1, r // 8))
        pygame.draw.circle(canvas, gcol, (x - r // 4 + tsw, y - r - r // 4), max(2, int(r * 0.75)))
        if v > 0.55 and r >= 8:
            pygame.draw.circle(canvas, _lt(gcol, 1.25), (x + r // 3 + tsw, y - r - r // 3), max(1, r // 4))

def draw_fx(b):
    z = cam["zoom"]
    lo, hi = FIELD.left - 10, FIELD.right + 10
    for p in b.get("fx", ()):
        sx, sy = w2s(p[0], p[1])
        if sx < lo or sx > hi or sy < FIELD.top or sy > FIELD.bottom:
            continue
        f = clamp(p[4] / max(0.01, p[5]), 0, 1)
        k6 = p[6]
        if k6 in ("parry", "block", "ring"):
            rad = int((3 + f * 15 * p[7]) * z) + 1
            c = (255, 232, 140) if k6 == "parry" else (214, 170, 110)
            pygame.draw.circle(canvas, c, (int(sx), int(sy)), rad, 2 if f < 0.4 else 1)
            if k6 == "parry":
                L = int((6 + f * 10) * z)
                pygame.draw.line(canvas, (255, 255, 220), (int(sx - L), int(sy - L)), (int(sx + L), int(sy + L)), 1)
                pygame.draw.line(canvas, (255, 255, 220), (int(sx - L), int(sy + L)), (int(sx + L), int(sy - L)), 1)
            continue
        if k6 == "slash":
            ang = math.atan2(p[3], p[2]) + (f - 0.5) * 2.2
            r0, r1 = 3 * z, (9 + 5 * p[7]) * z
            c = p[8] or (240, 240, 230)
            c = (int(c[0]), int(c[1] * (1 - 0.5 * f)), int(c[2] * (1 - 0.5 * f)))
            pygame.draw.line(canvas, c, (int(sx + math.cos(ang) * r0), int(sy + math.sin(ang) * r0)),
                             (int(sx + math.cos(ang) * r1), int(sy + math.sin(ang) * r1)), 2)
            continue
        if k6 == "fall":
            r = max(2, int(p[7] * z))
            h = max(1, int(r * (1.0 - f * 0.8)))
            pygame.draw.ellipse(canvas, p[8], (int(sx - r), int(sy - h + f * r * 0.6), r * 2, h * 2))
            continue
        if k6 == "stick":
            ex, ey = int(sx - p[2] * 7 * z), int(sy - p[3] * 7 * z)
            pygame.draw.line(canvas, (225, 215, 180), (int(sx), int(sy)), (ex, ey), 1)
            pygame.draw.line(canvas, (170, 60, 50), (ex, ey), (int(ex - p[2] * 3), int(ey - p[3] * 3)), 2)
            continue
        if k6 in ("chip", "blood", "spray"):
            c = p[8] or (150, 24, 22)
            pygame.draw.circle(canvas, c, (int(sx), int(sy)), max(1, int(1.6 * z)))
            continue
        if p[6] == "dust":
            r = max(1, int(p[7] * z * (0.6 + f)))
            c = (int(150 - 20 * f), int(136 - 18 * f), int(100 - 10 * f))
            pygame.draw.circle(canvas, c, (int(sx), int(sy)), r, 0 if f < 0.5 else 1)
        else:
            c = (255, int(230 - 90 * f), int(120 - 80 * f))
            pygame.draw.line(canvas, c, (int(sx), int(sy)), (int(sx + p[2] * 0.05 * z), int(sy + p[3] * 0.05 * z)), 1)

def tile_hash(x, y, k=0):
    return (x * 73856093 ^ y * 19349663 ^ k * 83492791) & 0xffff

def draw_tile_decor(r, x, y):
    # Empty settlement plots get deterministic scenery: trees, a pond, rocks or flowers.
    h = tile_hash(x, y)
    kind = h % 6
    cx, cy = r.centerx, r.centery
    if kind in (0, 1):
        for k in range(2 + kind):
            ox = ((h >> (k * 3)) % 40) - 20
            oy = ((h >> (k * 2 + 1)) % 22) - 8
            tx, ty = cx + ox, cy + oy
            pygame.draw.rect(canvas, (86, 62, 40), (tx - 1, ty, 3, 7))
            pygame.draw.circle(canvas, (44, 84, 46), (tx, ty - 2), 7)
            pygame.draw.circle(canvas, (60, 104, 58), (tx - 2, ty - 4), 4)
    elif kind == 2:
        pygame.draw.ellipse(canvas, (58, 96, 118), (cx - 22, cy - 9, 44, 22))
        pygame.draw.ellipse(canvas, (96, 140, 160), (cx - 22, cy - 9, 44, 22), 1)
        pygame.draw.line(canvas, (150, 190, 205), (cx - 8, cy), (cx + 2, cy), 1)
    elif kind == 3:
        for k in range(3):
            ox = ((h >> (k * 4)) % 36) - 18
            oy = ((h >> (k * 3 + 2)) % 20) - 6
            pygame.draw.circle(canvas, (112, 112, 104), (cx + ox, cy + oy), 4 + k)
            pygame.draw.circle(canvas, (146, 146, 138), (cx + ox - 1, cy + oy - 1), 2)
    elif kind == 4:
        for k in range(8):
            ox = ((h >> (k * 2)) % 54) - 27
            oy = ((h >> (k * 2 + 1)) % 30) - 12
            col = [(230, 200, 90), (220, 120, 140), (230, 230, 230)][k % 3]
            pygame.draw.circle(canvas, col, (cx + ox, cy + oy), 2)
    else:
        for k in range(5):
            ox = ((h >> (k * 3)) % 50) - 25
            oy = ((h >> (k * 3 + 1)) % 28) - 10
            pygame.draw.line(canvas, (80, 120, 62), (cx + ox, cy + oy), (cx + ox - 2, cy + oy - 5), 1)
            pygame.draw.line(canvas, (80, 120, 62), (cx + ox, cy + oy), (cx + ox + 2, cy + oy - 5), 1)

def draw_map_glyph(r, tile, x, y):
    # Terrain and holder symbols on the world map.
    ter = tile.get("terrain", "plains")
    cx, cy = r.right - 16, r.y + 15
    h = tile_hash(x, y, 7)
    if ter == "forest":
        for k in range(2):
            pygame.draw.polygon(canvas, (36, 78, 40), [(cx - 8 + k * 9, cy + 6), (cx - 3 + k * 9, cy - 7),
                                                       (cx + 2 + k * 9, cy + 6)])
    elif ter == "hills":
        pygame.draw.polygon(canvas, (128, 118, 90), [(cx - 12, cy + 6), (cx - 4, cy - 6), (cx + 4, cy + 6)])
        pygame.draw.polygon(canvas, (146, 134, 104), [(cx - 2, cy + 6), (cx + 6, cy - 3), (cx + 14, cy + 6)])
    elif ter == "marsh":
        for k in range(3):
            pygame.draw.line(canvas, (80, 120, 100), (cx - 10 + k * 8, cy + 6), (cx - 10 + k * 8, cy - 4), 1)
        pygame.draw.line(canvas, (100, 150, 170), (cx - 12, cy + 8), (cx + 8, cy + 8), 1)
    if tile["owner"] == 1:
        if (x, y) != CAPITAL:
            bx, by = r.right - 30, r.bottom - 14
            pygame.draw.rect(canvas, (180, 140, 90), (bx, by, 7, 6))
            pygame.draw.polygon(canvas, (150, 70, 55), [(bx - 1, by), (bx + 3, by - 4), (bx + 8, by)])
            pygame.draw.rect(canvas, (180, 140, 90), (bx + 10, by + 1, 6, 5))
            pygame.draw.polygon(canvas, (150, 70, 55), [(bx + 9, by + 1), (bx + 13, by - 3), (bx + 17, by + 1)])
    else:
        fac = tile.get("faction")
        bx, by = r.right - 30, r.bottom - 14
        if fac == "Bandits":
            pygame.draw.polygon(canvas, (120, 90, 60), [(bx, by + 8), (bx + 7, by - 4), (bx + 14, by + 8)])
            pygame.draw.line(canvas, (30, 24, 20), (bx + 7, by - 4), (bx + 7, by + 8), 1)
        elif fac == "Tribes":
            pygame.draw.rect(canvas, (110, 80, 50), (bx + 5, by - 4, 3, 12))
            pygame.draw.circle(canvas, (200, 190, 160), (bx + 6, by - 4), 4)
        else:
            pygame.draw.rect(canvas, (170, 170, 176), (bx, by, 14, 8))
            for k in range(3):
                pygame.draw.rect(canvas, (170, 170, 176), (bx + k * 5, by - 3, 3, 3))

def draw_ping_marks():
    for p in pings:
        r = map_rect(*p["tile"])
        pulse = 5 + int(4 * abs(math.sin(pygame.time.get_ticks() / 250.0)))
        pygame.draw.circle(canvas, (255, 90, 60), (r.x + 14, r.y + 14), 8 + pulse, 2)
        pygame.draw.circle(canvas, (255, 210, 90), (r.x + 14, r.y + 14), 5)

# -------------------- 5.3: DRAW BATTLEFIELD STRUCTURES ----------------------

def _srect(x, y, w, h):
    sx, sy = w2s(x, y)
    z = cam["zoom"]
    return pygame.Rect(int(sx), int(sy), max(2, int(w * z)), max(2, int(h * z)))

def draw_structs(env, low):
    z = cam["zoom"]
    for (rx, ry, rw, rh) in env.get("rivers", ()):
        r = _srect(rx, ry, rw, rh)
        pygame.draw.rect(canvas, (60, 96, 124), r)
        if not low:
            for k in range(0, rh, 36):
                a = _srect(rx + 6, ry + k, rw - 12, 2)
                pygame.draw.line(canvas, (110, 150, 176), (a.x, a.y), (a.right, a.y), 1)
    br = env.get("bridge")
    if br:
        r = _srect(*br)
        pygame.draw.rect(canvas, (128, 96, 60), r)
        for k in range(0, r.w, 6):
            pygame.draw.line(canvas, (92, 66, 40), (r.x + k, r.y), (r.x + k, r.bottom), 1)
        pygame.draw.rect(canvas, (84, 60, 38), r, 2)
    for (px, py, pw, ph) in env.get("roads", ()):
        pygame.draw.rect(canvas, (128, 108, 78), _srect(px, py, pw, ph))
        if not low:
            r = _srect(px, py, pw, ph)
            pygame.draw.line(canvas, (150, 130, 96), (r.x, r.y + 2), (r.right, r.y + 2), 1)
            pygame.draw.line(canvas, (104, 88, 62), (r.x, r.bottom - 2), (r.right, r.bottom - 2), 1)
    for s in env.get("structs", ()):
        k = s["kind"]
        r = _srect(s["x"], s["y"], s["w"], s["h"])
        if r.right < FIELD.left - 40 or r.x > FIELD.right + 40 or r.bottom < FIELD.top - 40 \
                or r.y > FIELD.bottom + 40:
            continue
        if (not low) and draw_struct_fancy(k, r, s):
            pass
        elif k == "farm":
            pygame.draw.rect(canvas, (150, 128, 70), r)
        elif k == "house":
            pygame.draw.rect(canvas, (182, 150, 108), r)
            pygame.draw.polygon(canvas, (150, 66, 52), [(r.x - 2, r.y + r.h // 2), (r.centerx, r.y - r.h // 3),
                                                         (r.right + 2, r.y + r.h // 2)])
            pygame.draw.rect(canvas, (70, 50, 34), (r.centerx - 2, r.bottom - max(3, r.h // 3), 4, max(3, r.h // 3)))
        elif k == "barn":
            pygame.draw.rect(canvas, (150, 70, 56), r)
            pygame.draw.polygon(canvas, (110, 48, 40), [(r.x - 2, r.y + 3), (r.centerx, r.y - r.h // 3),
                                                         (r.right + 2, r.y + 3)])
            pygame.draw.line(canvas, (230, 220, 200), (r.x + 3, r.y + 4), (r.right - 3, r.bottom - 3), 1)
            pygame.draw.line(canvas, (230, 220, 200), (r.right - 3, r.y + 4), (r.x + 3, r.bottom - 3), 1)
        elif k == "fence":
            pygame.draw.rect(canvas, (112, 82, 52), r)
            n = max(2, (max(r.w, r.h)) // 10)
            for i in range(n + 1):
                if r.w >= r.h:
                    pygame.draw.line(canvas, (80, 58, 38), (r.x + i * r.w // n, r.y - 2), (r.x + i * r.w // n, r.bottom + 2), 2)
                else:
                    pygame.draw.line(canvas, (80, 58, 38), (r.x - 2, r.y + i * r.h // n), (r.right + 2, r.y + i * r.h // n), 2)
        elif k == "stakes":
            pygame.draw.rect(canvas, (100, 76, 50), r)
        elif k == "wall":
            pygame.draw.rect(canvas, (132, 132, 128), r)
            pygame.draw.rect(canvas, (90, 90, 88), r, 1)
            if not low:
                for i in range(0, max(r.w, r.h), 9):
                    if r.w >= r.h:
                        pygame.draw.rect(canvas, (150, 150, 146), (r.x + i, r.y - 3, 5, 4))
                    else:
                        pygame.draw.rect(canvas, (150, 150, 146), (r.x - 3, r.y + i, 4, 5))
        elif k == "tower":
            pygame.draw.rect(canvas, (126, 126, 122), r)
            pygame.draw.rect(canvas, (86, 86, 84), r, 2)
            for i in range(3):
                pygame.draw.rect(canvas, (150, 150, 146), (r.x + i * (r.w // 3), r.y - 4, max(2, r.w // 4), 4))
            pygame.draw.circle(canvas, (60, 60, 60), r.center, max(2, r.w // 6))
        elif k == "tent":
            pygame.draw.polygon(canvas, (140, 112, 78), [(r.x, r.bottom), (r.centerx, r.y - 4), (r.right, r.bottom)])
            pygame.draw.line(canvas, (60, 44, 30), (r.centerx, r.y - 4), (r.centerx, r.bottom), 1)
        elif k == "hut":
            pygame.draw.ellipse(canvas, (120, 90, 56), r)
            pygame.draw.polygon(canvas, (170, 140, 72), [(r.x - 2, r.centery), (r.centerx, r.y - 6), (r.right + 2, r.centery)])
        elif k == "wagon":
            pygame.draw.rect(canvas, (118, 86, 52), r)
            pygame.draw.rect(canvas, (70, 50, 32), r, 2)
            pygame.draw.line(canvas, (200, 190, 160), (r.x + 2, r.centery), (r.right - 2, r.centery), 1)
            for wy in (r.y, r.bottom):
                pygame.draw.circle(canvas, (60, 44, 30), (r.centerx, wy), max(2, min(r.w, r.h) // 3))
        elif k == "well":
            pygame.draw.circle(canvas, (96, 96, 92), r.center, max(3, r.w // 2))
            pygame.draw.circle(canvas, (50, 80, 110), r.center, max(2, r.w // 3))
        elif k == "totem":
            pygame.draw.rect(canvas, (96, 66, 40), (r.centerx - 2, r.y - 12, 5, 22))
            pygame.draw.circle(canvas, (210, 200, 170), (r.centerx, r.y - 12), 4)
        if s.get("stl"):
            col = SETTLE_COLOR.get(s.get("styp"), (90, 150, 190))
            pygame.draw.rect(canvas, (120, 200, 255), r.inflate(6, 6), 2)
            px, py = r.centerx, r.y - max(6, int(8 * z))
            pygame.draw.line(canvas, (230, 230, 220), (px, py), (px, py - int(16 * z) - 6), 2)
            pygame.draw.polygon(canvas, col, [(px, py - int(16 * z) - 6), (px + int(12 * z) + 4, py - int(12 * z) - 3), (px, py - int(8 * z))])
            pygame.draw.polygon(canvas, (250, 250, 240), [(px, py - int(16 * z) - 6), (px + int(12 * z) + 4, py - int(12 * z) - 3), (px, py - int(8 * z))], 1)

SETTLE_LETTER = {"Watch Post": "W", "Fort": "F", "Village": "V", "Supply Depot": "D"}
SETTLE_COLOR = {"Watch Post": (90, 150, 190), "Fort": (140, 90, 70), "Village": (170, 140, 80),
                "Supply Depot": (110, 150, 100)}

def draw_settle_mark(r, tile):
    s = tile.get("settle")
    if not s or tile["owner"] != 1:
        return
    bx, by = r.x + 3, r.y + 3
    pygame.draw.rect(canvas, SETTLE_COLOR.get(s["type"], (120, 120, 120)), (bx, by, 22, 13), border_radius=3)
    pygame.draw.rect(canvas, (20, 20, 18), (bx, by, 22, 13), 1, border_radius=3)
    draw_text(SETTLE_LETTER.get(s["type"], "?") + str(s["level"]), bx + 3, by - 2, (255, 255, 240), TINY)

# -------------------- WORLD MAP OVERHAUL (0.5.6) --------------------
MAP_LAYERS = ["Political", "Terrain", "Military", "Economy", "Logistics", "Security"]
map_layer = "Political"
map_leg_sel = None
TERRAIN_COL = {"plains": (112, 138, 78), "forest": (62, 98, 56), "hills": (140, 128, 92), "marsh": (84, 116, 102)}

def _mix(a, b, k):
    return (int(a[0] + (b[0] - a[0]) * k), int(a[1] + (b[1] - a[1]) * k), int(a[2] + (b[2] - a[2]) * k))

def draw_map_tile(r, tile, x, y):
    fac = "Realm" if tile["owner"] == 1 else tile["faction"]
    fcol = HOUSES.get(tile.get("house"), None) if fac == "Kingdom" else None
    fcol = fcol or FACTION_COLORS.get(fac, (115, 125, 85))
    base = TERRAIN_COL.get(tile.get("terrain", "plains"), TERRAIN_COL["plains"])
    k = {"Political": 0.55, "Terrain": 0.0}.get(map_layer, 0.22)
    pygame.draw.rect(canvas, _mix(base, fcol, k), r, border_radius=5)
    h = tile_hash(x, y, 11)
    ter = tile.get("terrain", "plains")
    # Scenery that follows the land: field strips, trees, rock, reeds, and a river on some tiles.
    if ter == "plains":
        for j in range(3):
            pygame.draw.line(canvas, _mix(base, (170, 160, 80), 0.5), (r.x + 5, r.y + 28 + j * 5 + h % 3), (r.x + 26, r.y + 28 + j * 5 + h % 3), 1)
    elif ter == "forest":
        for j in range(5):
            tx, ty = r.x + 6 + (j * 11 + h) % 48, r.y + 28 + (j * 7 + h // 3) % 16
            pygame.draw.polygon(canvas, (30, 70, 36), [(tx - 3, ty + 4), (tx, ty - 5), (tx + 3, ty + 4)])
    elif ter == "hills":
        pygame.draw.polygon(canvas, (112, 102, 78), [(r.x + 4, r.bottom - 6), (r.x + 14, r.bottom - 18), (r.x + 24, r.bottom - 6)])
    elif ter == "marsh":
        pygame.draw.ellipse(canvas, (74, 120, 140), (r.x + 8, r.bottom - 14, 30, 8))
    if h % 5 == 0:
        pygame.draw.line(canvas, (88, 146, 190), (r.x, r.bottom - 8 - h % 6), (r.right, r.y + 10 + h % 10), 2)   # river
    # Border: faction colour as a thin edge, not an opaque tile.
    pygame.draw.rect(canvas, fcol, r, 2, border_radius=5)

def route_segments():
    # Count how many owned lands use each hop so busy hops are drawn as main roads.
    use = {}
    for yy in range(MAP_H):
        for xx in range(MAP_W):
            t = territories[yy][xx]
            if t["owner"] != 1 or (xx, yy) == CAPITAL or t["raid"] > 0:
                continue
            p = owned_path(xx, yy)
            if not p:
                continue
            for i in range(len(p) - 1):
                key = tuple(sorted((tuple(p[i]), tuple(p[i + 1]))))
                use[key] = use.get(key, 0) + 1
    return use

def _dashed(a, b, col, w=2, seg=6):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1.0, math.hypot(dx, dy))
    n = int(d // (seg * 2)) + 1
    for i in range(n):
        s0, s1 = i * seg * 2 / d, min(1.0, (i * seg * 2 + seg) / d)
        pygame.draw.line(canvas, col, (a[0] + dx * s0, a[1] + dy * s0), (a[0] + dx * s1, a[1] + dy * s1), w)

def draw_map_roads():
    use = route_segments()
    for (a, b), n in use.items():
        ra, rb = map_rect(*a), map_rect(*b)
        pa, pb = ra.center, rb.center
        if n >= 2:
            pygame.draw.line(canvas, (120, 84, 48), pa, pb, 4)                 # main road
        else:
            pygame.draw.line(canvas, (150, 112, 70), pa, pb, 2)                # dirt road
        ta, tb = territories[a[1]][a[0]], territories[b[1]][b[0]]
        for t in (ta, tb):
            s = t.get("settle")
            if s and s["type"] == "Supply Depot":
                _dashed(pa, pb, (90, 150, 255), 2)                             # military supply
    for cv in convoys:
        p = cv["path"]
        for i in range(len(p) - 1):
            _dashed(map_rect(*p[i]).center, map_rect(*p[i + 1]).center, (240, 200, 70), 2)   # trade route
    for yy in range(MAP_H):
        for xx in range(MAP_W):
            t = territories[yy][xx]
            if t["owner"] == 1 and t["raid"] > 0:
                c = map_rect(xx, yy).center
                pygame.draw.line(canvas, (230, 60, 40), (c[0] - 7, c[1] - 7), (c[0] + 7, c[1] + 7), 3)   # blocked route
                pygame.draw.line(canvas, (230, 60, 40), (c[0] - 7, c[1] + 7), (c[0] + 7, c[1] - 7), 3)
            elif t["owner"] != 1 and map_layer in ("Military", "Security") and adjacent_to_kingdom(xx, yy):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = xx + dx, yy + dy
                    if 0 <= nx < MAP_W and 0 <= ny < MAP_H and territories[ny][nx]["owner"] == 1:
                        pygame.draw.line(canvas, (220, 70, 60), map_rect(xx, yy).center, map_rect(nx, ny).center, 2)   # enemy-held route

def draw_settle_icon(r, tile, ticks):
    s = tile.get("settle")
    if not s or tile["owner"] != 1:
        return
    lv = int(s.get("level", 1))
    bx, by = r.x + 3, r.y + 3
    wall = (150, 150, 156)
    if s["type"] == "Village":
        n = 1 + lv                                            # village -> town as it grows
        for j in range(n):
            hx, hy = bx + (j % 3) * 8, by + (j // 3) * 7
            pygame.draw.rect(canvas, (176, 138, 90), (hx, hy + 3, 6, 5))
            pygame.draw.polygon(canvas, (150, 70, 55), [(hx - 1, hy + 3), (hx + 3, hy - 1), (hx + 7, hy + 3)])
        if lv >= 2:
            pygame.draw.line(canvas, wall, (bx - 1, by + 16), (bx + 26, by + 16), 1)           # partial wall
        sm = (ticks // 90 + tile_hash(0, 0, lv)) % 12
        pygame.draw.circle(canvas, (200, 200, 200), (bx + 3 + sm // 6, by - 2 - sm // 3), 1)      # chimney smoke
    elif s["type"] in ("Fort", "Watch Post"):
        w = 8 + 3 * lv if s["type"] == "Fort" else 8
        pygame.draw.rect(canvas, wall, (bx, by + 4, w, 11))
        pygame.draw.rect(canvas, wall, (bx - 2, by, 5, 15))
        if s["type"] == "Fort" and lv >= 2:
            pygame.draw.rect(canvas, wall, (bx + w - 3, by, 5, 15))                         # corner towers: castle
            pygame.draw.rect(canvas, (60, 60, 64), (bx + w // 2 - 2, by + 9, 4, 6))          # gate
        if s["type"] == "Fort" and lv >= 3:
            pygame.draw.rect(canvas, (176, 176, 182), (bx + w // 2 - 3, by - 3, 7, 8))       # keep
        fl = 2 if (ticks // 250) % 2 else 0
        pygame.draw.line(canvas, (90, 70, 40), (bx, by - 1), (bx, by - 6), 1)
        pygame.draw.polygon(canvas, (60, 130, 230), [(bx, by - 6), (bx + 5, by - 4 + fl), (bx, by - 2)])  # banner
    else:                                                      # Supply Depot
        for j in range(1 + lv):
            pygame.draw.rect(canvas, (150, 110, 60), (bx + j * 7, by + 6, 6, 6))
            pygame.draw.rect(canvas, (60, 40, 20), (bx + j * 7, by + 6, 6, 6), 1)
    draw_text(SETTLE_LETTER.get(s["type"], "?") + str(lv), r.x + 3, r.bottom - 15, (255, 255, 240), TINY)

def draw_map_legions(ticks):
    global map_leg_sel
    seen = {}
    for L in legions:
        pos = tuple(L["pos"])
        seen[pos] = seen.get(pos, 0) + 1
        r = map_rect(*pos)
        ox = r.x + 6 + (seen[pos] - 1) * 14
        oy = r.y + r.h // 2 - 4 + int(2 * math.sin(ticks / 400.0 + L["id"]))
        n = duty_count("leg:%s" % L["id"])
        col = (80, 160, 255) if L["status"].startswith("On station") or L["status"] == "Idle" else (255, 210, 90)
        pygame.draw.line(canvas, (90, 70, 40), (ox, oy + 12), (ox, oy - 4), 2)
        pygame.draw.polygon(canvas, col, [(ox, oy - 4), (ox + 9, oy - 1 + (ticks // 250) % 2), (ox, oy + 3)])
        pygame.draw.polygon(canvas, (20, 20, 20), [(ox, oy - 4), (ox + 9, oy - 1), (ox, oy + 3)], 1)
        draw_text(str(n), ox + 2, oy + 4, (255, 255, 255), TINY)
        if map_leg_sel == L["id"]:
            pygame.draw.circle(canvas, COLORS["gold"], (ox, oy + 2), 12, 2)
        button("MAPLEG_%s" % L["id"], "", ox - 8, oy - 6, 20, 20, (40, 40, 30))
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] == 1 and t["raid"] > 0:
                c = map_rect(x, y).center
                pygame.draw.line(canvas, (250, 240, 200), (c[0] - 12, c[1] + 11), (c[0] - 2, c[1] + 1), 2)   # crossed swords
                pygame.draw.line(canvas, (250, 240, 200), (c[0] - 2, c[1] + 11), (c[0] - 12, c[1] + 1), 2)
                if (ticks // 200) % 2:
                    pygame.draw.circle(canvas, (255, 140, 40), (c[0] + 10, c[1] + 6), 3)                    # fire

def draw_map_layer_info(r, tile, x, y):
    # Extra numbers that depend on the selected layer.
    if map_layer == "Military" and tile["owner"] != 1:
        draw_text(f"{enemy_force_size(tile)}", r.right - 22, r.y + 3, (255, 210, 180), SMALL)
    elif map_layer == "Economy":
        draw_text(f"+{tile['gold']}g", r.right - 30, r.y + 3, (240, 220, 120), TINY)
    elif map_layer == "Security" and tile["owner"] == 1 and (x, y) != CAPITAL:
        draw_text(f"{int(route_risk(x, y, escort_level) * 100)}%", r.right - 26, r.y + 3, (255, 160, 140), TINY)
    elif map_layer == "Logistics" and tile["owner"] == 1 and (x, y) != CAPITAL:
        draw_text(f"{int(sum(tile['stock'].values()))}", r.right - 26, r.y + 3, (170, 215, 255), TINY)

def draw_map_layer_buttons():
    for i, nm in enumerate(MAP_LAYERS):
        button("LAYER_" + nm, nm.upper(), 318 + i * 88, 62, 84, 28, COLORS["green"] if map_layer == nm else COLORS["panel2"], TINY)
    button("MZ_IN", "+", 914, 116, 40, 34, COLORS["blue"], SMALL)
    button("MZ_OUT", "-", 914, 154, 40, 34, COLORS["blue"], SMALL)
    button("MZ_RESET", "1x", 914, 192, 40, 34, COLORS["panel2"], TINY)

def draw_map_leg_card():
    L = next((l for l in legions if l["id"] == map_leg_sel), None)
    if not L:
        return False
    panel((316, 462, 626, 124))
    n = duty_count("leg:%s" % L["id"])
    comp = {}
    for s in roster:
        if s["duty"] == "leg:%s" % L["id"]:
            comp[s["kind"]] = comp.get(s["kind"], 0) + 1
    cmd = next((c for c in commanders if c.get("id") == L.get("cmd")), None) if "commanders" in globals() else None
    draw_text(f"{L['name']}  -  {n} soldiers", 326, 468, COLORS["gold"], SMALL)
    draw_text("Commander: " + (cmd["name"] if cmd else "your commander"), 326, 492, COLORS["white"], TINY)
    draw_text("Regiments: " + ", ".join(f"{k} {v}" for k, v in comp.items()), 326, 508, COLORS["white"], TINY)
    draw_text(f"Stance {L.get('stance', 'BALANCED')}   Mission: {L['mission']}", 326, 524, COLORS["white"], TINY)
    tgt = territories[L["target"][1]][L["target"][0]]["name"] if L.get("target") else "wherever needed"
    eta = max(0, int(L.get("timer", 0)))
    draw_text(f"Position {tuple(L['pos'])}  Destination: {tgt}  ETA ~{eta}s", 326, 540, COLORS["white"], TINY)
    draw_text(f"Status: {L['status']}", 326, 556, COLORS["grey"], TINY)
    button("MAPLEG_NONE", "CLOSE", 860, 468, 76, 26, COLORS["panel2"], TINY)
    return True

# -------------------- TERRITORY DETAIL PANEL (0.5.7) --------------------
terr_panel = False
terr_tab = 0
TERR_TABS = ["Overview", "Economy", "Military", "Settlements", "Logistics"]

def draw_terr_panel():
    x, y = selected_tile
    tile = territories[y][x]
    r = pygame.Rect(130, 60, 700, 480)
    button("TERR_BG", "", 0, 0, LOGICAL_W, LOGICAL_H, (0, 0, 0))
    panel((r.x, r.y, r.w, r.h))
    buttons["TERR_BOX"] = r
    draw_text(f"{tile['name']}  ({x + 1},{y + 1})", r.x + 16, r.y + 10, COLORS["gold"], FONT)
    button("TERR_CLOSE", "CLOSE", r.right - 96, r.y + 8, 84, 32, COLORS["panel2"], SMALL)
    for i, nm in enumerate(TERR_TABS):
        button("TERR_TAB_%d" % i, nm.upper(), r.x + 16 + i * 134, r.y + 48, 130, 30, COLORS["green"] if terr_tab == i else COLORS["panel2"], TINY)
    mine = tile["owner"] == 1
    owner = "Your Realm" if mine else (tile.get("house") or tile["faction"])
    lines = []
    if terr_tab == 0:
        lines = [f"Held by: {owner}", f"Terrain: {tile.get('terrain', 'plains')}",
                 f"Rent yield: {tile['gold']} gold, {tile['food']} food",
                 ("RAIDED: " + str(int(tile["raid"])) + "s of blockade left") if tile["raid"] > 0 else "Quiet.",
                 "Settlement: " + ((tile["settle"]["type"] + " L" + str(tile["settle"]["level"])) if tile.get("settle") else "none")]
    elif terr_tab == 1:
        if mine:
            lines = [f"Rent: {tile['gold']} gold and {tile['food']} food per cycle.",
                     "Stock waiting for the next convoy:"] + ["   " + k + ": " + str(int(v)) for k, v in tile["stock"].items()]
        else:
            lines = [f"Capture would give {int(tile['gold'] * 1.5)} gold and {tile['food']} food.", "Not yours, so it produces nothing for you yet."]
    elif terr_tab == 2:
        if mine:
            g = duty_count("grd:%d,%d" % (x, y))
            lg = [L for L in legions if tuple(L["pos"]) == (x, y)]
            lines = [f"Guards stationed: {g}", f"Legions here: {len(lg)}" + ("  (" + ", ".join(L["name"] for L in lg) + ")" if lg else ""),
                     f"Guard target (command post): {duty_targets.get('grd:%d,%d' % (x, y), 0)}"]
        else:
            lines = [f"Enemy strength {tile['strength']}, about {enemy_force_size(tile)} troops.",
                     "Adjacent to your realm: " + str(adjacent_to_kingdom(x, y))]
    elif terr_tab == 3:
        s = tile.get("settle")
        if s:
            lines = [f"{s['type']}  level {s['level']}", SETTLE_SHORT.get(s["type"], "")]
        else:
            lines = ["No settlement. Build a Watch Post, Fort, Village or Supply Depot from the world map panel."] if mine else ["Not yours."]
    else:
        if mine and (x, y) != CAPITAL:
            path = owned_path(x, y) if tile["raid"] <= 0 else None
            steps = (len(path) - 1) if path else 0
            esc = escort_level
            lines = ["Route: " + ("connected, %d steps" % steps if path else "BLOCKED or not connected"),
                     f"Travel time: about {int(steps * STEP_T)} seconds each way",
                     f"Ambush risk: {int(route_risk(x, y, esc) * 100)}% per step",
                     f"Security rating: escort level {esc}, legions cover {int(legion_cover() * 100) if 'legion_cover' in globals() else 0}%",
                     f"Capacity: {int(sum(tile['stock'].values()))} goods waiting; convoys carry what is ready"]
        else:
            lines = ["The capital is where every convoy ends." if (x, y) == CAPITAL else "Not part of your road network."]
    yy = r.y + 100
    for ln in lines:
        for part in wrap_text(ln, 80):
            draw_text(part, r.x + 20, yy, COLORS["white"], SMALL)
            yy += 24

# -------------------- DRAW: BATTLE VIEWER -------------------

TREES = [(random.randint(20, WORLD_W - 20), random.randint(20, WORLD_H - 20),
          random.randint(8, 15)) for _ in range(26)]
ROCKS = [(random.randint(20, WORLD_W - 20), random.randint(20, WORLD_H - 20),
          random.randint(4, 8)) for _ in range(14)]

ARMOR_COL = {1: (150, 122, 84), 2: (176, 124, 62), 3: (150, 156, 162),
             4: (168, 174, 182), 5: (122, 86, 72), 6: (208, 213, 224)}
HELM_COL = {1: (150, 112, 72), 2: (128, 134, 140), 3: (170, 176, 186), 4: (216, 221, 231)}
SHIELD_COL = {1: (140, 100, 60), 2: (118, 124, 130), 3: (176, 182, 192)}
ORD_ABBR = {"ADVANCE": "ADV", "HOLD": "HOLD", "SHIELD WALL": "WALL",
            "CHARGE": "CHG", "FLANK": "FLK", "RETREAT": "RET"}

def shade(c, f):
    return tuple(int(clamp(v * f, 0, 255)) for v in c)

def qshade(c, q):
    # Poor gear looks dull and rusty; masterwork gleams.
    return shade(c, 0.72) if q == 0 else shade(c, 1.15) if q == 2 else c

def faction_color(side):
    return COLORS["player"] if side == "player" else COLORS["enemy"]

def draw_support(u):
    z = cam["zoom"]
    sx, sy = w2s(u.x, u.y)
    if sx < -30 or sx > LOGICAL_W + 30 or sy < FIELD.top - 40 or sy > FIELD.bottom + 30:
        return
    r = max(3, int(UNIT_STATS[u.kind]["r"] * z))
    base = faction_color(u.side)
    ix, iy = int(sx), int(sy)
    t = battle["t"] if battle else 0.0
    dark = (25, 25, 25)
    if u.kind == "Commander" and u.side == "player" and not getattr(u, "deputy", False):
        base = cmd_color() or base                      # your commander wears the cloak you chose
        lk = cmd_look()
    else:
        lk = None
    if u.kind == "Commander":
        if u.mounted:
            rect = pygame.Rect(ix - int(r * 1.5), iy - int(r * 0.6), int(r * 3), int(r * 1.6))
            pygame.draw.ellipse(canvas, (95, 70, 50), rect)
            pygame.draw.circle(canvas, base, (ix, iy - int(r * 0.6)), max(3, int(r * 0.75)))
        else:
            pygame.draw.circle(canvas, base, (ix, iy), r)
        pygame.draw.circle(canvas, COLORS["gold"], (ix, iy), r + 2, 2)
        if lk and r >= 3:
            hr = max(2, int(r * 0.55))
            hy = iy - r - hr + 1
            pygame.draw.circle(canvas, SKIN_TONES[lk["skin"]], (ix, hy), hr)
            if lk["style"] != 0:
                pygame.draw.circle(canvas, HAIR_TONES[lk["hair"]], (ix, hy - hr // 3), max(1, hr - 1))
                pygame.draw.circle(canvas, SKIN_TONES[lk["skin"]], (ix + u.face * max(1, hr // 3), hy + hr // 4), max(1, hr - 2))
            if lk.get("beard") and lk["sex"] != "F" and r >= 5:
                pygame.draw.circle(canvas, HAIR_TONES[lk["hair"]], (ix, hy + hr), max(1, hr // 2))
            if lk["sex"] == "F" and lk["style"] >= 3 and r >= 5:
                pygame.draw.line(canvas, HAIR_TONES[lk["hair"]], (ix - u.face * hr, hy), (ix - u.face * hr, hy + 2 * hr), 2)
        pygame.draw.line(canvas, COLORS["gold"], (ix, iy - r), (ix + u.face * 3, iy - r * 2), 2)
        if u.gesture > 0:
            pygame.draw.line(canvas, COLORS["gold"], (ix, iy),
                             (ix + u.face * r * 2, iy - int(r * 2.4)), 3)
    elif u.kind == "Bearer":
        pygame.draw.circle(canvas, base, (ix, iy), r)
        pygame.draw.circle(canvas, dark, (ix, iy), r, 1)
        px = ix + u.face * r
        top = iy - int(r * 4.5)
        pygame.draw.line(canvas, (120, 90, 60), (px, iy + r), (px, top), 2)
        wave = int(math.sin(t * 6.0) * r * 0.4)
        pts = [(px, top), (px + u.face * int(r * 3), top + int(r * 0.7) + wave),
               (px, top + int(r * 1.7))]
        pygame.draw.polygon(canvas, base, pts)
        pygame.draw.polygon(canvas, dark, pts, 1)
    elif getattr(u, "role", None):
        med = u.role == "medic"
        col = (236, 236, 228) if med else _lt(base, 0.8)
        if settings["graphics"] != "LOW" and r >= 6:
            draw_model(u, ix, iy, r, col, (150, 150, 160), dark)
            cy_ = iy
        else:
            pygame.draw.circle(canvas, col, (ix, iy), r)
            pygame.draw.circle(canvas, dark, (ix, iy), r, 1)
            cy_ = iy
        if med:
            k = max(2, r // 3)
            pygame.draw.rect(canvas, (200, 36, 36), (ix - k, cy_ - k // 3, 2 * k + 1, max(2, 2 * k // 3)))
            pygame.draw.rect(canvas, (200, 36, 36), (ix - k // 3, cy_ - k, max(2, 2 * k // 3), 2 * k + 1))
            tr = getattr(u, "treat", None)
            if tr is not None and tr.alive:
                tx, ty = w2s(tr.x, tr.y)
                pygame.draw.line(canvas, (90, 220, 110), (ix, iy), (int(tx), int(ty)), 1)
                p = int(r * 0.5 + 2 * math.sin(t * 8))
                pygame.draw.line(canvas, (90, 230, 120), (int(tx) - p, int(ty) - r * 2), (int(tx) + p, int(ty) - r * 2), 2)
                pygame.draw.line(canvas, (90, 230, 120), (int(tx), int(ty) - r * 2 - p), (int(tx), int(ty) - r * 2 + p), 2)
        else:
            pygame.draw.circle(canvas, COLORS["gold"], (ix, iy - r * 2), max(2, r // 3))
    else:
        pygame.draw.circle(canvas, base, (ix, iy), r)
        pygame.draw.circle(canvas, dark, (ix, iy), r, 1)
        pygame.draw.line(canvas, (225, 205, 120), (ix, iy - r // 2),
                         (ix + u.face * r * 2, iy - r), 2)
    if u.hurt > 0:
        pygame.draw.circle(canvas, (255, 255, 255), (ix, iy), r + 3, 1)

def draw_marks(b, low):
    z = cam["zoom"]
    t = b["t"]
    mk = b["marks"]
    lo, hi = FIELD.left - 10, FIELD.right + 10
    pf = fade_for("print_fade")
    mud = b.get("mud", 0.0)
    for (px, py, face, pt) in mk["prints"]:
        age = t - pt
        if age > pf:
            continue
        sx, sy = w2s(px, py)
        if sx < lo or sx > hi or sy < FIELD.top or sy > FIELD.bottom:
            continue
        c = (66, 90, 50) if age < 10 else (74, 100, 57)
        if mud > 0.3:
            c = (58, 44, 32) if age < pf * 0.7 else (74, 58, 42)
        elif b.get("weather") == "Snow":
            c = (150, 158, 168)
        pygame.draw.circle(canvas, c, (int(sx), int(sy)), max(1, int((2.2 if mud > 0.3 else 1.6) * z)))
        pygame.draw.circle(canvas, c, (int(sx - face * 3 * z), int(sy + 2 * z)), max(1, int(1.4 * z)))
    bf = fade_for("blood_fade")
    for (bx, by, size, bt) in mk["blood"]:
        sx, sy = w2s(bx, by)
        if sx < lo or sx > hi or sy < FIELD.top or sy > FIELD.bottom:
            continue
        age = t - bt
        if age > bf:
            continue
        c = (130, 28, 26) if age < 30 else ((92, 24, 22) if age < bf * 0.7 else (74, 34, 30))
        pygame.draw.circle(canvas, c, (int(sx), int(sy)), max(1, int(size * z * 0.8)))
    df = fade_for("drop_fade")
    for (dx, dy, kind, ang, shield, side, dt0) in mk["drops"]:
        if t - dt0 > df:
            continue
        sx, sy = w2s(dx, dy)
        if sx < lo or sx > hi or sy < FIELD.top or sy > FIELD.bottom:
            continue
        ln = (9 if kind == "Spearmen" else 5) * z
        ex, ey = sx + math.cos(ang) * ln, sy + math.sin(ang) * ln
        pygame.draw.line(canvas, (190, 190, 182), (int(sx), int(sy)), (int(ex), int(ey)), max(1, int(z)))
        if shield:
            pygame.draw.circle(canvas, (105, 78, 48), (int(sx + 5 * z), int(sy + 3 * z)), max(2, int(3.5 * z)), 1)

def draw_civilians(b):
    z = cam["zoom"]
    t = b["t"]
    for c in b["civs"]:
        x = c["x"] + 14 * math.sin(t * 0.5 + c["ph"])
        y = c["y"] + 9 * math.cos(t * 0.7 + c["ph"])
        sx, sy = w2s(x, y)
        if sx < FIELD.left - 10 or sx > FIELD.right + 10 or sy < FIELD.top or sy > FIELD.bottom:
            continue
        ix, iy, r = int(sx), int(sy), max(2, int(4 * z))
        pygame.draw.circle(canvas, (150, 130, 100), (ix, iy), r)
        pygame.draw.circle(canvas, (222, 190, 150), (ix, iy - r), max(1, r // 2))
        col = {"water": (90, 140, 200), "litter": (235, 225, 200), "ammo": (150, 110, 60)}[c["role"]]
        pygame.draw.rect(canvas, col, (ix + r // 2, iy - r // 2, max(2, r // 2 + 1), max(2, r // 2 + 1)))
        if c["role"] == "litter":
            pygame.draw.line(canvas, col, (ix - r, iy + r), (ix + r, iy + r), 1)

def settings_clock():
    return pygame.time.get_ticks() / 1000.0

def draw_soldier(u):
    if u.support:
        draw_support(u)
        return
    z = cam["zoom"]
    sx, sy = w2s(u.x, u.y)
    if sx < -20 or sx > LOGICAL_W + 20 or sy < FIELD.top - 20 or sy > FIELD.bottom + 20:
        return
    st = UNIT_STATS[u.kind]
    r = max(2, int(st["r"] * z * body_scale(u.look)))
    if u.down > 0:                                   # knocked flat by a charge
        ix, iy = int(sx), int(sy)
        pygame.draw.ellipse(canvas, shade(getattr(u, "tint", None) or faction_color(u.side), 0.7), (ix - r * 2, iy - r // 2, r * 4, max(3, r)))
        pygame.draw.ellipse(canvas, (25, 25, 25), (ix - r * 2, iy - r // 2, r * 4, max(3, r)), 1)
        for k in range(3):
            a = settings_clock() * 6 + k * 2.1
            pygame.draw.circle(canvas, (255, 230, 120), (ix + int(math.cos(a) * r), iy - r + int(math.sin(a) * 2)), 1)
        return
    base = getattr(u, "tint", None) or faction_color(u.side)
    col = (250, 245, 230) if u.hurt > 0 else base
    if u.state == "rout":
        col = shade(col, 0.7)
    dark = (25, 25, 25)
    ix, iy = int(sx), int(sy)
    atier, aq = u.kit["armor"]
    acol = qshade(ARMOR_COL[atier], aq)
    ring = max(1, r // 2)
    top_y = iy
    if r >= 3 and settings["graphics"] != "LOW":          # a soft shadow on the grass under every soldier
        pygame.draw.ellipse(canvas, (55, 74, 46), (ix - r, iy + int(r * 0.55), r * 2, max(2, r // 2)))
    if settings["graphics"] != "LOW" and ((u.kind == "Cavalry" and r >= 5) or (u.kind != "Cavalry" and r >= 6)):
        draw_model(u, ix, iy, r, col, acol, dark)
        draw_unit_overlays(u, ix, iy, r, z, aq, int(r * 0.9))
        return
    if u.kind == "Cavalry":
        rect = pygame.Rect(ix - int(r * 1.4), iy - int(r * 0.8), int(r * 2.8), int(r * 1.6))
        pygame.draw.ellipse(canvas, col, rect)
        pygame.draw.ellipse(canvas, dark, rect, 1)
        top_y = iy - int(r * 0.7)
        pygame.draw.circle(canvas, acol, (ix + u.face * int(r * 0.3), top_y), max(2, int(r * 0.6)))
        if r >= 3:
            hc = shade(col, 0.6)
            for lx in (-1.1, -0.5, 0.5, 1.1):                        # horse legs
                pygame.draw.line(canvas, hc, (ix + int(r * lx), iy + int(r * 0.6)), (ix + int(r * lx), iy + int(r * 1.5)), 1)
            nx, ny = ix + u.face * int(r * 1.5), iy - int(r * 0.7)  # neck and head
            pygame.draw.line(canvas, hc, (ix + u.face * int(r * 1.1), iy - int(r * 0.2)), (nx, ny), max(1, r // 2))
            pygame.draw.circle(canvas, hc, (nx + u.face * (r // 3), ny - 1), max(1, r // 3))
            pygame.draw.line(canvas, shade(col, 0.5), (ix - u.face * int(r * 1.4), iy - int(r * 0.2)), (ix - u.face * int(r * 1.9), iy + int(r * 0.4)), 1)
    elif u.kind == "Archers":
        fw = u.look and u.look.get("sex") == "F"
        w2 = int(r * 1.45) if fw else r
        pts = [(ix, iy - r), (ix - w2, iy + r), (ix + w2, iy + r)]
        pygame.draw.polygon(canvas, col, pts)
        pygame.draw.polygon(canvas, acol, pts, ring)
        if fw and r >= 4:
            pygame.draw.line(canvas, shade(col, 0.6), (ix - r // 2, iy), (ix + r // 2, iy), 2)
        top_y = iy - r
    else:
        fw = u.look and u.look.get("sex") == "F" and r >= 3
        if fw:
            # narrow shoulders, a cinched waist and a flared skirt
            pygame.draw.polygon(canvas, col, [(ix - int(r * 0.55), iy - int(r * 0.2)), (ix + int(r * 0.55), iy - int(r * 0.2)),
                                              (ix + int(r * 1.4), iy + r), (ix - int(r * 1.4), iy + r)])
            pygame.draw.ellipse(canvas, col, (ix - int(r * 0.75), iy - r, int(r * 1.5), int(r * 1.3)))
            pygame.draw.polygon(canvas, dark, [(ix - int(r * 0.55), iy - int(r * 0.2)), (ix + int(r * 0.55), iy - int(r * 0.2)),
                                               (ix + int(r * 1.4), iy + r), (ix - int(r * 1.4), iy + r)], 1)
            pygame.draw.line(canvas, shade(col, 0.55), (ix - int(r * 0.6), iy + int(r * 0.05)), (ix + int(r * 0.6), iy + int(r * 0.05)), 2)
            if r >= 4:
                pygame.draw.line(canvas, acol, (ix - int(r * 1.1), iy + r), (ix + int(r * 1.1), iy + r), ring)
        else:
            if u.look and r >= 3:
                bw = int(r * (1.35 if u.look.get("build") == "broad" else 1.2))
                pygame.draw.ellipse(canvas, shade(col, 0.88), (ix - bw, iy - int(r * 0.7), bw * 2, int(r * 1.4)))
            pygame.draw.circle(canvas, col, (ix, iy), r)
            if r >= 3:
                pygame.draw.circle(canvas, acol, (ix, iy), r, ring)
            pygame.draw.circle(canvas, dark, (ix, iy), r, 1)
        top_y = iy
    # Head: skin, hair and beard come from the soldier's look.
    ht, hq = u.kit["helm"]
    hy = top_y - int(r * 0.9)
    if u.look and r >= 4 and settings["graphics"] != "LOW":
        lk = u.look
        hr = max(2, int(r * 0.5))
        pygame.draw.circle(canvas, SKIN_TONES[lk["skin"]], (ix, hy), hr)
        if ht == 0 and lk["style"] != 0:
            hc = HAIR_TONES[lk["hair"]]
            pygame.draw.circle(canvas, hc, (ix, hy - hr // 3), max(1, hr - (0 if lk["style"] == 2 else 1)), 0)
            pygame.draw.circle(canvas, SKIN_TONES[lk["skin"]], (ix + u.face * max(1, hr // 3), hy + hr // 4), max(1, hr - 2))
        if lk.get("beard") and lk.get("sex", "M") != "F" and r >= 5:
            pygame.draw.circle(canvas, HAIR_TONES[lk["hair"]], (ix, hy + hr), max(1, hr // 2))
        if lk.get("sex") == "F" and lk["style"] >= 3 and r >= 5:
            hc = HAIR_TONES[lk["hair"]]
            if lk["style"] == 3:                          # ponytail
                pygame.draw.line(canvas, hc, (ix - u.face * hr, hy), (ix - u.face * (hr + max(2, hr)), hy + hr), 2)
            else:                                         # braid down the back
                pygame.draw.line(canvas, hc, (ix - u.face * hr, hy), (ix - u.face * hr, hy + 2 * hr + 1), 2)
    if ht > 0:
        pygame.draw.circle(canvas, qshade(HELM_COL[ht], hq), (ix, hy), max(1, int(r * 0.5)))
        if ht >= 4:
            pygame.draw.line(canvas, base, (ix, hy - int(r * 0.4)),
                             (ix + u.face * max(1, int(r * 0.4)), hy - int(r * 1.3)), 2)
    # Shield.
    stier, sq_ = u.kit["shield"]
    if stier > 0 and u.kind in ("Infantry", "Spearmen"):
        sw, sh = max(2, int(r * 0.55)), max(4, int(r * 1.6))
        rect = pygame.Rect(ix + u.face * int(r * 0.9) - sw // 2, iy - sh // 2, sw, sh)
        pygame.draw.rect(canvas, qshade(SHIELD_COL[stier], sq_), rect)
        pygame.draw.rect(canvas, dark, rect, 1)
    # Weapon.
    wt, wq = u.kit["weapon"]
    wc = qshade((min(235, 150 + wt * 16),) * 3, wq)
    if u.kind == "Archers":
        bx = ix + u.face * int(r * 1.1)
        pygame.draw.lines(canvas, (150, 110, 60), False, [(bx, iy - r), (bx + u.face * max(2, r // 2), iy), (bx, iy + r)], 2)
        pygame.draw.line(canvas, (225, 225, 215), (bx, iy - r), (bx, iy + r), 1)
    elif u.kind == "Spearmen":
        tx, ty = ix + u.face * int(r * (3.0 + 0.1 * wt)), iy - int(r * 0.5)
        pygame.draw.line(canvas, (140, 105, 60), (ix - u.face * r, iy + int(r * 0.3)), (tx, ty), 2)
        pygame.draw.polygon(canvas, wc, [(tx, ty), (tx - u.face * max(2, r // 2), ty - max(1, r // 4)), (tx - u.face * max(2, r // 2), ty + max(1, r // 4))])
    elif u.kind == "Infantry":
        ex2, ey2 = ix - u.face * int(r * (1.2 + 0.12 * wt)), iy - int(r * 0.8)
        pygame.draw.line(canvas, wc, (ix - u.face * 1, iy), (ex2, ey2), 2 if r >= 4 else 1)
        if r >= 4:
            pygame.draw.line(canvas, (150, 110, 60), (ix - u.face * int(r * 0.3), iy + 1), (ix - u.face * int(r * 0.3), iy - int(r * 0.5)), 1)
    draw_unit_overlays(u, ix, iy, r, z, aq)

def draw_unit_overlays(u, ix, iy, r, z, aq, lift=0):
    if aq == 2 and not lift:
        pygame.draw.circle(canvas, COLORS["gold"], (ix, iy), max(1, r // 3))
    # Rank markers: veterans carry a gold pip, knights a gold ring.
    if u.rank >= 1 and r >= 5 and z >= 1.0 and not u.support:
        draw_rank_badge(ix, iy - r - 5 - lift, u.rank, max(2, min(5, r // 2)))
    elif u.rank >= 4:
        pygame.draw.circle(canvas, COLORS["gold"], (ix - r, iy - r), max(1, r // 4))
    if u.leader and r >= 3 and not u.support:
        lc = COLORS["gold"] if u.side == "player" else (230, 90, 70)
        pygame.draw.line(canvas, (230, 230, 220), (ix, iy - r - 2 - lift), (ix, iy - r - 18 - lift), 1)
        flag = pygame.Rect(ix + 1, iy - r - 18 - lift, 12, 10)
        pygame.draw.rect(canvas, lc, flag)
        pygame.draw.rect(canvas, (20, 20, 20), flag, 1)
        if u.sq:
            draw_text(str(u.sq.get("num", "")), flag.x + 3, flag.y - 1, (20, 20, 20), TINY)
    if u.weight > 1 and r >= 4 and z >= 0.8:
        draw_text("x%d" % u.weight, ix - r, iy + r + 1, (255, 255, 255), TINY)
    if u.swing > 0:
        ex = ix + int(u.swing_dir[0] * (r + 9 * z + 3))
        ey = iy + int(u.swing_dir[1] * (r + 9 * z + 3))
        pygame.draw.line(canvas, (255, 240, 170), (ix, iy), (ex, ey), 2)
    if u.inj >= 30 and r >= 4:
        pygame.draw.line(canvas, (210, 50, 45), (ix - r // 2, iy - r // 2), (ix + r // 2, iy + r // 2), 2)
    if u.side == "player" and u.name and ((z >= 1.8 and (u.rank >= 4 or getattr(u, "leader", False))) or z >= 3.2):
        draw_text(u.name, ix - 28, iy - r - 20 - lift, (235, 230, 200), TINY)
    if u.hp < u.maxhp and z >= 0.9:
        w = max(8, int(r * 2.2))
        pygame.draw.rect(canvas, (30, 30, 30), (ix - w // 2, iy - r - 8 - lift, w, 3))
        pygame.draw.rect(canvas, (90, 200, 90),
                         (ix - w // 2, iy - r - 8 - lift, int(w * clamp(u.hp / u.maxhp, 0, 1)), 3))

def draw_banner_drop(bn, t):
    z = cam["zoom"]
    sx, sy = w2s(bn["x"], bn["y"])
    col = faction_color(bn["side"])
    pygame.draw.line(canvas, (120, 90, 60), (int(sx - 12 * z), int(sy)), (int(sx + 14 * z), int(sy + 3 * z)), 2)
    cloth = [(int(sx - 10 * z), int(sy)), (int(sx + 8 * z), int(sy + 2 * z)),
             (int(sx + 10 * z), int(sy + 10 * z)), (int(sx - 6 * z), int(sy + 8 * z))]
    pygame.draw.polygon(canvas, shade(col, 0.8), cloth)
    pygame.draw.polygon(canvas, (25, 25, 25), cloth, 1)
    pygame.draw.circle(canvas, COLORS["gold"], (int(sx), int(sy)),
                       int((24 + 4 * math.sin(t * 3.0)) * z) + 1, 1)    # rally landmark

def draw_signal(s, t):
    p = (t - s["t0"]) / s["dur"]
    if p < 0:
        return
    z = cam["zoom"]
    x0, y0 = w2s(s["x0"], s["y0"])
    x1, y1 = w2s(s["x1"], s["y1"])
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0 - 45 * z
    pts = []
    steps = 12
    for i in range(steps + 1):
        q = min(1.0, p) * i / float(steps)
        a, b2, c = (1 - q) ** 2, 2 * q * (1 - q), q * q
        pts.append((int(a * x0 + b2 * mx + c * x1), int(a * y0 + b2 * my + c * y1)))
    if len(pts) >= 2:
        pygame.draw.lines(canvas, s["color"], False, pts, 2)
    pygame.draw.circle(canvas, (255, 255, 255), pts[-1], 4)
    if p > 1.0:
        pygame.draw.circle(canvas, s["color"], (int(x1), int(y1)),
                           int((p - 1.0) * 60 * z) + 4, 2)

def draw_squad_flags(b):
    t = b["t"]
    z = cam["zoom"]
    for kind, sq in b["squads"]["player"].items():
        cx, cy = squad_center(sq)
        if cx is None:
            continue
        sx, sy = w2s(cx, cy)
        sx, sy = int(sx), int(sy)
        order = sq["order"]
        col = ORDER_COLORS[order]
        top = sy - int(34 + 8 * z)
        pygame.draw.line(canvas, (120, 90, 60), (sx, sy - 14), (sx, top), 2)
        pygame.draw.polygon(canvas, col, [(sx, top), (sx + 14, top + 5), (sx, top + 10)])
        label = f"{kind[:3].upper()} {ORD_ABBR[order]}"
        if sq["pending"]:
            label += f" >{ORD_ABBR[sq['pending']['order']]} {max(0, sq['pending']['left']):.0f}s"
        draw_text(label, sx + 16, top - 2, COLORS["white"], TINY)
        if sq["flash"] > 0:
            pygame.draw.circle(canvas, col, (sx, sy), int(16 + (0.9 - sq["flash"]) * 34), 2)
        if sq["shock"] > 0:
            k = 8 + int(3 * math.sin(t * 14.0))
            pts = [(sx - k, top - 26), (sx + k, top - 26), (sx + k, top - 26 + k),
                   (sx, top - 26 + 2 * k), (sx - k, top - 26 + k)]
            pygame.draw.polygon(canvas, (200, 60, 50), pts, 2)
            pygame.draw.line(canvas, (255, 230, 200), (sx - 2, top - 26), (sx + 2, top - 26 + k), 2)

def draw_battlefield(b):
    pygame.draw.rect(canvas, (28, 34, 26), FIELD)
    canvas.set_clip(FIELD)
    z = cam["zoom"]
    t = b["t"]
    x0, y0 = w2s(0, 0)
    x1, y1 = w2s(WORLD_W, WORLD_H)
    ground = pygame.Rect(int(x0), int(y0), int(x1 - x0), int(y1 - y0))
    low = settings["graphics"] == "LOW"
    texd = draw_ground(b, ground, z, low)
    for i in range(1, 10):
        if low or texd:
            break
        sx, _ = w2s(i * WORLD_W / 10.0, 0)
        if i % 2:
            pygame.draw.line(canvas, (90, 120, 69), (int(sx), ground.top), (int(sx), ground.bottom), int(40 * z))
    pygame.draw.rect(canvas, COLORS["gold"], ground, 2)
    mx, _ = w2s(WORLD_W / 2.0, 0)
    pygame.draw.line(canvas, (110, 140, 85), (int(mx), ground.top), (int(mx), ground.bottom), 1)
    draw_env(b, low)
    draw_marks(b, low)
    draw_puddles(b, low)
    draw_civilians(b)
    for (cx, cy, side, kind, left) in (b["corpses"][-80:] if low else b["corpses"][-300:]):
        sx, sy = w2s(cx, cy)
        r = max(2, int(UNIT_STATS[kind]["r"] * z * clamp(left / 6.0, 0.4, 1)))
        c = (95, 105, 135) if side == "player" else (140, 90, 80)
        pygame.draw.line(canvas, c, (int(sx - r), int(sy - r)), (int(sx + r), int(sy + r)), 2)
        pygame.draw.line(canvas, c, (int(sx - r), int(sy + r)), (int(sx + r), int(sy - r)), 2)
    for bn in b["banners"]:
        draw_banner_drop(bn, t)
    for u in sorted([u for u in b["units"] if u.alive], key=lambda q: q.y):
        draw_soldier(u)
    draw_fx(b)
    for s in b["signals"]:
        draw_signal(s, t)
    for a in b["arrows"]:
        sx, sy = w2s(a["x"], a["y"])
        pygame.draw.line(canvas, (235, 225, 190), (int(sx), int(sy)),
                         (int(sx - a["vx"] * 9 * z), int(sy - a["vy"] * 9 * z)), 2)
    clean = settings.get("effects") == "CLEAN"
    for (ex, ey, et, crit) in (b["effects"][-12:] if low else b["effects"][-5:] if clean else b["effects"]):
        if clean and not crit:
            continue
        sx, sy = w2s(ex, ey)
        rad = int((2 + et * (12 if clean else 30)) * z) + 1
        c = (255, 120, 90) if crit else ((255, 220, 120) if et < 0.18 else (220, 120, 70))
        pygame.draw.circle(canvas, c, (int(sx), int(sy)), rad + (2 if crit else 0), 1)
    draw_weather(b)
    draw_ambient(b)
    draw_formation_overlay(b)
    battle_switch_buttons()
    draw_squad_flags(b)
    draw_backup_markers(b)
    canvas.set_clip(None)

def losses_text(b, side):
    d = b["dead"][side]
    return f"Inf {d['Infantry']}  Arc {d['Archers']}  Spr {d['Spearmen']}  Cav {d['Cavalry']}"

def draw_battle_hud(b):
    pygame.draw.rect(canvas, (30, 32, 28), (0, 52, LOGICAL_W, 52))
    p_now, e_now = troops_left(b, "player"), troops_left(b, "enemy")
    draw_text("YOUR ARMY", 14, 56, COLORS["player"], SMALL)
    draw_text(f"{p_now} troops", 14, 76, COLORS["white"], SMALL)
    draw_text("ENEMY ARMY", 836, 56, COLORS["enemy"], SMALL)
    draw_text(f"{e_now} troops", 836, 76, COLORS["white"], SMALL)
    draw_text("BATTLE FOR " + b["name"].upper(), 300, 55, COLORS["gold"], SMALL)
    draw_text(battle_phase(b) + f"   {int(b['t'])}s   {b['tactic'].get('player') or b['strategy']}", 300, 73, COLORS["white"], TINY)
    p_hp, e_hp = active_hp(b, "player"), active_hp(b, "enemy")
    frac = clamp(p_hp / max(1.0, p_hp + e_hp), 0, 1)
    bar = pygame.Rect(270, 90, 420, 11)
    pygame.draw.rect(canvas, COLORS["enemy"], bar)
    pygame.draw.rect(canvas, COLORS["player"], (bar.x, bar.y, int(bar.w * frac), bar.h))
    pygame.draw.rect(canvas, (20, 20, 20), bar, 1)
    draw_text(f"{int(frac * 100)}%", bar.right + 8, 88, COLORS["white"], TINY)

def draw_battle_controls(b):
    pygame.draw.rect(canvas, (30, 32, 28), (0, 472, LOGICAL_W, 128))
    draw_text("Your losses: " + losses_text(b, "player"), 12, 476, COLORS["player"], TINY)
    draw_text("Enemy losses: " + losses_text(b, "enemy"), 12, 490, COLORS["enemy"], TINY)
    cmd = b["cmd"]["player"]["Commander"]
    if cmd.alive:
        status, col = "ALIVE - orders reach squads after their discipline delay", COLORS["green"]
    elif b["repl_done"]["player"]:
        status, col = "FALLEN - a replacement officer leads", COLORS["gold"]
    else:
        status, col = "FALLEN - orders delayed until an officer steps forward", (230, 110, 90)
    draw_text("Commander: " + status, 400, 476, col, TINY)
    T = tactics_of(b, "player")
    draw_text(f"{commander['name']}  L{commander['level']} {tactics_label(commander['level'])}"
              f"  |  {b['style']['player']}: {b['tactic'].get('player') or b['strategy']}", 400, 490, COLORS["white"], TINY)
    sb = b.get("settle")
    if sb:
        draw_text(f"{sb['type']} L{sb['level']} backs the defenders: +{int((sb['hp'] - 1) * 100)}% tough, "
                  f"+{int((sb['dmg'] - 1) * 100)}% damage", 12, 492, (200, 230, 160), TINY)
    draw_text("The commander directs the battle. You watch.", 12, 506, COLORS["grey"], TINY)
    wx = b.get("weather", "Clear")
    lay = b.get("layout") or {}
    draw_text(f"Weather: {wx}  mud {int(b.get('mud', 0) * 100)}%", 12, 534, (190, 215, 235), TINY)
    draw_text(f"Enemy commander: {tactics_label(b['tac']['enemy'])}  ({b['style']['enemy']}: "
              f"{b['tactic'].get('enemy') or 'improvising'})", 12, 520,
              COLORS["enemy"], TINY)
    draw_text("Recent orders:", 400, 504, COLORS["gold"], TINY)
    log = b["log"][-3:]
    for i, (lt, text) in enumerate(reversed(log)):
        draw_text(f"{int(lt)}s  {text}"[:44], 400 + (i // 2) * 270, 518 + (i % 2) * 14,
                  COLORS["white"], TINY)
    if T == 0:
        draw_text("No officer in command", 700, 490, (230, 110, 90), TINY)
    x, y = 12, 552
    for key, label, w in [("B_PAUSE", "RESUME" if battle_paused else "PAUSE", 90),
                          ("B_SPEED", f"SPEED {battle_speed}x", 90),
                          ("B_ZOOMOUT", "ZOOM -", 66), ("B_ZOOMIN", "ZOOM +", 66),
                          ("B_LEFT", "<", 44), ("B_RIGHT", ">", 44),
                          ("B_UP", "^", 44), ("B_DOWN", "v", 44),
                          ("B_RESET", "RESET", 70), ("B_SKIP", "SKIP", 70),
                          ("B_SOUND", "SOUND ON" if settings["sound"] else "SOUND OFF", 90),
                          ("B_FORM", "FORMS", 70)]:
        button(key, label, x, y, w, 38, f=TINY)
        x += w + 8

def draw_result_overlay(b):
    res = b["result"]
    r = pygame.Rect(150, 110, 660, 350)
    panel(r, (24, 26, 22))
    pygame.draw.rect(canvas, COLORS["gold"], r, 3, border_radius=8)
    col = {"VICTORY": COLORS["green"], "DEFEAT": COLORS["red"],
           "RETREAT": COLORS["gold"]}[res["outcome"]]
    draw_text(res["outcome"], r.x + 20, r.y + 14, col, TITLE)
    draw_text(f"Duration: {int(res['time'])}s", r.x + 230, r.y + 26, COLORS["grey"], SMALL)
    names = ["Infantry", "Archers", "Spearmen", "Cavalry"]
    heads = [("Friendly casualties", res["friendly_dead"]),
             ("Surviving soldiers", res["survivors"]),
             ("Enemy casualties", res["enemy_dead"])]
    for i, (title, data) in enumerate(heads):
        yy = r.y + 66 + i * 24
        draw_text(title + ":", r.x + 20, yy, COLORS["gold"], SMALL)
        draw_text("   ".join(f"{n[:3]} {data[n]}" for n in names), r.x + 230, yy, COLORS["white"], SMALL)
    yy = r.y + 146
    draw_text("Rewards, promotions and territory", r.x + 20, yy, COLORS["gold"], SMALL)
    for i, line in enumerate((res["rewards"] or ["No spoils this time."])[:6]):
        draw_text(line[:92], r.x + 20, yy + 22 + i * 16, COLORS["white"], TINY)
    yy = r.y + 266
    draw_text("Equipment damage and salvage", r.x + 20, yy, COLORS["gold"], SMALL)
    for i, line in enumerate((res["gear"] or ["No equipment was damaged."])[:3]):
        draw_text(line[:92], r.x + 20, yy + 22 + i * 16, COLORS["white"], TINY)
    button("B_CONTINUE", "CONTINUE", r.right - 190, r.y + 14, 170, 44, COLORS["green"])

def draw_battle():
    canvas.fill((30, 32, 28))
    b = battle
    if b is None:
        draw_topbar()
        draw_text("BATTLE VIEWER", 25, 70, COLORS["gold"])
        draw_text("No battle is in progress. Launch one from the World Map.", 25, 108, COLORS["white"], SMALL)
        if battle_report:
            res = battle_report
            draw_text(f"LAST BATTLE: {res['outcome']} at {res['name']}", 25, 160, COLORS["gold"], SMALL)
            names = ["Infantry", "Archers", "Spearmen", "Cavalry"]
            for i, (title, data) in enumerate([("Your casualties", res["friendly_dead"]),
                                               ("Survivors", res["survivors"]),
                                               ("Enemy casualties", res["enemy_dead"])]):
                draw_text(title + ":  " + "   ".join(f"{n} {data[n]}" for n in names),
                          25, 195 + i * 28, COLORS["white"], SMALL)
            for i, line in enumerate((res["rewards"] + res["gear"])[:9]):
                draw_text(line[:100], 25, 295 + i * 18, COLORS["grey"], TINY)
        button("NAV_MAP", "OPEN WORLD MAP", 25, 500, 220, 44, COLORS["red"])
        return
    draw_battlefield(b)
    draw_battle_hud(b)
    draw_battle_controls(b)
    draw_topbar()
    if b["result"] is not None:
        draw_result_overlay(b)

# -------------------- 0.7.0: DETAILED SOLDIER AND HORSE MODELS ----------------
# Used when a soldier is big enough on screen. Small soldiers keep the cheap sprite.

HORSE_COATS = [(122, 82, 52), (96, 66, 44), (156, 124, 90), (66, 52, 46), (200, 200, 194), (44, 42, 42), (140, 100, 62)]

def _lt(c, f):
    return (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)))

def model_head(u, hx, hy, hr, f, ht, hq, col, hood=False):
    lk = u.look or {}
    skin = SKIN_TONES[lk.get("skin", 1) % len(SKIN_TONES)]
    hair = HAIR_TONES[lk.get("hair", 1) % len(HAIR_TONES)]
    pygame.draw.circle(canvas, skin, (hx, hy), hr)
    if hood:
        hc = _lt(col, 0.6)
        pygame.draw.circle(canvas, hc, (hx - f * max(1, hr // 4), hy - max(1, hr // 5)), hr + max(1, hr // 5))
        pygame.draw.circle(canvas, skin, (hx + f * max(1, hr // 2), hy + max(1, hr // 4)), max(2, int(hr * 0.62)))
        pygame.draw.circle(canvas, (35, 30, 28), (hx + f * max(1, hr // 2), hy), max(1, hr // 7))
        return
    if ht == 0:
        if lk.get("style", 1) != 0:
            pygame.draw.circle(canvas, hair, (hx, hy - hr // 3), max(1, hr - 1))
            pygame.draw.circle(canvas, skin, (hx + f * max(1, hr // 3), hy + hr // 4), max(1, hr - 2))
        if lk.get("beard") and lk.get("sex", "M") != "F" and hr >= 3:
            pygame.draw.circle(canvas, hair, (hx, hy + hr - 1), max(1, hr // 2))
        if lk.get("sex") == "F" and lk.get("style", 1) >= 3 and hr >= 3:
            ex = hx - f * hr
            pygame.draw.line(canvas, hair, (ex, hy), (ex - f * max(1, hr // 2), hy + int(hr * (1.8 if lk["style"] == 4 else 1.2))), max(2, hr // 2))
    pygame.draw.circle(canvas, (35, 30, 28), (hx + f * max(1, hr // 2), hy), max(1, hr // 6))   # eye
    if ht > 0:
        hc = qshade(HELM_COL[ht], hq)
        rim = _lt(hc, 0.55)
        if ht == 1:                                    # leather cap
            pygame.draw.circle(canvas, hc, (hx, hy - hr // 5), hr + 1)
            pygame.draw.circle(canvas, skin, (hx + f * max(1, hr // 2), hy + hr // 2), max(1, hr - 1))
        elif ht == 2:                                  # iron cap with nasal bar
            pygame.draw.circle(canvas, hc, (hx, hy - hr // 4), hr + 1)
            pygame.draw.line(canvas, rim, (hx + f * max(1, hr // 2), hy - hr // 2), (hx + f * max(1, hr // 2), hy + hr // 2), max(1, hr // 4))
            pygame.draw.circle(canvas, skin, (hx + f * hr // 2, hy + hr // 2), max(1, hr // 2))
        elif ht == 3:                                  # kettle hat
            pygame.draw.circle(canvas, hc, (hx, hy - hr // 3), hr)
            pygame.draw.ellipse(canvas, hc, (hx - hr - hr // 2, hy - hr // 4, hr * 3, max(2, hr // 2 + 1)))
            pygame.draw.ellipse(canvas, rim, (hx - hr - hr // 2, hy - hr // 4, hr * 3, max(2, hr // 2 + 1)), 1)
        else:                                          # great helm with plume
            pygame.draw.circle(canvas, hc, (hx, hy), hr + 1)
            pygame.draw.line(canvas, (25, 25, 28), (hx - hr // 2 + f * hr // 3, hy), (hx + hr // 2 + f * hr // 3, hy), max(1, hr // 4))
            pygame.draw.line(canvas, (25, 25, 28), (hx + f * hr // 3, hy - hr // 2), (hx + f * hr // 3, hy + hr // 2), 1)
            pygame.draw.line(canvas, col, (hx, hy - hr), (hx - f * max(2, hr), hy - hr - max(2, int(hr * 1.1))), max(2, hr // 2))
        pygame.draw.circle(canvas, (255, 255, 255), (hx - max(1, hr // 3), hy - max(1, hr // 2)), max(1, hr // 5))

def model_torso(u, ix, iy, r, col, acol, dark, fem, atier):
    sh = iy - int(r * 0.62)
    hem = iy + int(r * 0.6)
    if fem:
        pts = [(ix - int(r * 0.5), sh), (ix + int(r * 0.5), sh), (ix + int(r * 0.34), iy), (ix + int(r * 0.95), hem + int(r * 0.2)),
               (ix - int(r * 0.95), hem + int(r * 0.2)), (ix - int(r * 0.34), iy)]
    else:
        pts = [(ix - int(r * 0.74), sh), (ix + int(r * 0.74), sh), (ix + int(r * 0.62), hem), (ix - int(r * 0.62), hem)]
    pygame.draw.polygon(canvas, col, pts)
    pygame.draw.line(canvas, _lt(col, 1.25), (ix, sh), (ix, hem), max(1, r // 5))        # tabard stripe
    if atier > 0 and not fem:
        inner = [(ix - int(r * 0.6), sh + 1), (ix + int(r * 0.6), sh + 1), (ix + int(r * 0.5), iy + int(r * 0.3)), (ix - int(r * 0.5), iy + int(r * 0.3))]
        pygame.draw.polygon(canvas, acol, inner)
        hi = _lt(acol, 1.35)
        lo = _lt(acol, 0.65)
        if atier == 1:                                   # quilted gambeson
            for k in range(3):
                yy = sh + int(r * (0.3 + 0.3 * k))
                pygame.draw.line(canvas, lo, (ix - int(r * 0.55), yy), (ix + int(r * 0.55), yy), 1)
        elif atier == 2:                                 # studded leather
            for k in range(2):
                for j in (-1, 0, 1):
                    pygame.draw.circle(canvas, hi, (ix + int(j * r * 0.32), sh + int(r * (0.35 + 0.4 * k))), max(1, r // 8))
        elif atier == 3:                                 # mail
            for k in range(4):
                yy = sh + int(r * (0.2 + 0.25 * k))
                pygame.draw.line(canvas, lo, (ix - int(r * 0.55), yy), (ix + int(r * 0.55), yy), 1)
                pygame.draw.line(canvas, hi, (ix - int(r * 0.45), yy + 1), (ix + int(r * 0.45), yy + 1), 1)
        else:                                            # plate and brigandine
            pygame.draw.ellipse(canvas, hi, (ix - int(r * 0.5), sh + 1, int(r * 0.5), int(r * 0.7)))
            pygame.draw.line(canvas, lo, (ix, sh + 1), (ix, iy + int(r * 0.3)), 1)
            if atier >= 5:
                for k in range(3):
                    yy = sh + int(r * (0.35 + 0.28 * k))
                    pygame.draw.line(canvas, lo, (ix - int(r * 0.55), yy), (ix + int(r * 0.55), yy), 1)
            if atier >= 4:                               # pauldrons
                for sg in (-1, 1):
                    pygame.draw.circle(canvas, acol, (ix + sg * int(r * 0.74), sh + 1), max(2, int(r * 0.3)))
                    pygame.draw.circle(canvas, hi, (ix + sg * int(r * 0.74) - 1, sh), max(1, int(r * 0.12)))
        pygame.draw.polygon(canvas, lo, inner, 1)
    pygame.draw.polygon(canvas, dark, pts, 1)
    belt = iy + int(r * 0.22)
    pygame.draw.line(canvas, (70, 48, 30), (ix - int(r * 0.6), belt), (ix + int(r * 0.6), belt), max(1, r // 6))
    pygame.draw.circle(canvas, COLORS["gold"], (ix, belt), max(1, r // 7))

def model_shield(u, ix, iy, r, col, f, stier, sq_):
    if stier <= 0:
        return
    sc = qshade(SHIELD_COL[stier], sq_)
    rim = _lt(sc, 0.5)
    cx, cy = ix + f * int(r * 0.98), iy - int(r * 0.05)
    if stier == 1:                                       # round wooden shield
        rad = max(3, int(r * 0.66))
        pygame.draw.circle(canvas, sc, (cx, cy), rad)
        pygame.draw.circle(canvas, rim, (cx, cy), rad, max(1, r // 6))
        pygame.draw.circle(canvas, _lt(sc, 1.3), (cx, cy), max(1, rad // 3))
        pygame.draw.line(canvas, rim, (cx, cy - rad), (cx, cy + rad), 1)
    elif stier == 2:                                     # steel heater shield
        w, h = max(3, int(r * 0.6)), max(5, int(r * 0.95))
        pts = [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h // 3), (cx, cy + h), (cx - w, cy + h // 3)]
        pygame.draw.polygon(canvas, sc, pts)
        pygame.draw.polygon(canvas, rim, pts, max(1, r // 6))
        pygame.draw.circle(canvas, col, (cx, cy - h // 4), max(1, w // 2))
    else:                                                # kite shield with a cross in the colours
        w, h = max(3, int(r * 0.62)), max(6, int(r * 1.15))
        pts = [(cx - w, cy - h + 1), (cx + w, cy - h + 1), (cx + w - 1, cy + h // 4), (cx, cy + h), (cx - w + 1, cy + h // 4)]
        pygame.draw.polygon(canvas, sc, pts)
        pygame.draw.line(canvas, col, (cx, cy - h + 2), (cx, cy + h - 2), max(1, w // 2))
        pygame.draw.line(canvas, col, (cx - w + 1, cy - h // 3), (cx + w - 1, cy - h // 3), max(1, w // 2))
        pygame.draw.polygon(canvas, rim, pts, max(1, r // 6))
    pygame.draw.circle(canvas, (255, 255, 255), (cx - max(1, r // 5), cy - max(2, int(r * 0.3))), max(1, r // 9))

def model_blade(ix, iy, r, f, wt, wq, hand, kind):
    # Sword, axe or mace held cocked back over the shoulder.
    wc = qshade((min(235, 150 + wt * 16),) * 3, wq)
    hx, hy = hand
    L = r * (1.25 + 0.14 * wt)
    tx, ty = hx - f * int(L * 0.5), hy - int(L * 0.86)
    pygame.draw.line(canvas, (96, 66, 38), (hx, hy), (hx + f * max(1, r // 6), hy + max(1, r // 4)), max(2, r // 4))   # grip
    if kind == 0:                                        # sword
        n = max(1.0, math.hypot(tx - hx, ty - hy))
        px, py = -(ty - hy) / n, (tx - hx) / n
        w = max(1.0, r * 0.11)
        pts = [(hx + px * w * 1.6, hy + py * w * 1.6), (hx - px * w * 1.6, hy - py * w * 1.6), (tx, ty)]
        pygame.draw.polygon(canvas, wc, pts)
        pygame.draw.line(canvas, (250, 250, 250), (hx, hy), (tx, ty), 1)
        pygame.draw.line(canvas, (190, 160, 70), (hx + px * r * 0.34, hy + py * r * 0.34), (hx - px * r * 0.34, hy - py * r * 0.34), max(2, r // 5))
    elif kind == 1:                                      # axe
        sx, sy = hx - f * int(L * 0.38), hy - int(L * 0.7)
        pygame.draw.line(canvas, (120, 86, 50), (hx, hy), (sx, sy), max(2, r // 4))
        pygame.draw.polygon(canvas, wc, [(sx, sy - int(r * 0.45)), (sx - f * int(r * 0.7), sy - int(r * 0.1)), (sx, sy + int(r * 0.4))])
        pygame.draw.line(canvas, (250, 250, 250), (sx - f * int(r * 0.66), sy - int(r * 0.1)), (sx - f * int(r * 0.2), sy - int(r * 0.35)), 1)
    else:                                                # mace
        sx, sy = hx - f * int(L * 0.34), hy - int(L * 0.62)
        pygame.draw.line(canvas, (120, 86, 50), (hx, hy), (sx, sy), max(2, r // 4))
        pygame.draw.circle(canvas, wc, (sx, sy), max(2, int(r * 0.34)))
        for a in range(4):
            ang = a * 1.57 + 0.4
            pygame.draw.circle(canvas, (230, 230, 230), (sx + int(math.cos(ang) * r * 0.36), sy + int(math.sin(ang) * r * 0.36)), max(1, r // 10))

def model_foot(u, ix, iy, r, col, acol, dark):
    f = u.face
    lk = u.look or {}
    fem = lk.get("sex") == "F"
    atier, aq = u.kit["armor"]
    ht, hq = u.kit["helm"]
    stier, sq_ = u.kit["shield"]
    wt, wq = u.kit["weapon"]
    ph = u.x * 0.33 + u.y * 0.21
    sw = math.sin(ph) * 0.3 * r
    hose = _lt(col, 0.5) if atier < 3 else (74, 74, 82)
    lw = max(2, int(r * 0.34))
    for sg, s_ in ((-1, sw), (1, -sw)):
        hx = ix + sg * int(r * 0.24)
        fx, fy = hx + int(s_), iy + int(r * 1.12)
        pygame.draw.line(canvas, hose, (hx, iy + int(r * 0.4)), (fx, fy), lw)
        pygame.draw.circle(canvas, (58, 42, 30), (fx + f * max(1, r // 8), fy), max(1, int(r * 0.22)))
    if u.rank >= 1 and not fem:                         # cloak behind the shoulders
        pygame.draw.polygon(canvas, _lt(col, 0.68), [(ix - int(r * 0.6), iy - int(r * 0.55)), (ix + int(r * 0.6), iy - int(r * 0.55)),
                                                      (ix - f * int(r * 1.15), iy + int(r * 1.0)), (ix - f * int(r * 0.5), iy + int(r * 0.95))])
    kind = u.kind
    seed = (hash(u.name or "") if getattr(u, "name", None) else id(u)) % 3
    if kind == "Archers":                               # quiver on the back
        qx, qy = ix - f * int(r * 0.55), iy - int(r * 0.5)
        pygame.draw.polygon(canvas, (110, 78, 46), [(qx - 2, qy), (qx + 2, qy), (qx - f * r // 3 + 2, qy + int(r * 0.95)), (qx - f * r // 3 - 2, qy + int(r * 0.95))])
        for k in range(3):
            pygame.draw.line(canvas, (230, 225, 200), (qx - f * k, qy - 1), (qx - f * k - f * 1, qy - max(2, r // 3)), 1)
    model_torso(u, ix, iy, r, col, acol, dark, fem, atier)
    hy = iy - int(r * 1.08)
    hr = max(2, int(r * 0.46))
    # weapon arm (rear) and weapon
    rs = (ix - f * int(r * 0.7), iy - int(r * 0.45))
    hand = (ix - f * int(r * 0.92), iy - int(r * 0.12))
    sleeve = acol if atier >= 3 else _lt(col, 0.8)
    pygame.draw.line(canvas, sleeve, rs, hand, max(2, r // 4))
    pygame.draw.circle(canvas, SKIN_TONES[lk.get("skin", 1) % len(SKIN_TONES)], hand, max(1, r // 6))
    if kind == "Infantry":
        model_blade(ix, iy, r, f, wt, wq, hand, seed)
    elif kind == "Spearmen":
        wc = qshade((min(235, 150 + wt * 16),) * 3, wq)
        bx, by = ix - f * int(r * 1.0), iy + int(r * 0.45)
        tx, ty = ix + f * int(r * (3.0 + 0.1 * wt)), iy - int(r * 0.55)
        pygame.draw.line(canvas, (146, 108, 62), (bx, by), (tx, ty), max(2, r // 4))
        n = max(1.0, math.hypot(tx - bx, ty - by))
        ux, uy = (tx - bx) / n, (ty - by) / n
        px, py = -uy, ux
        hl = max(3, int(r * 0.7))
        pygame.draw.polygon(canvas, wc, [(tx, ty), (tx - ux * hl + px * hl * 0.32, ty - uy * hl + py * hl * 0.32),
                                         (tx - ux * hl - px * hl * 0.32, ty - uy * hl - py * hl * 0.32)])
        pygame.draw.line(canvas, (255, 255, 255), (tx, ty), (tx - ux * hl * 0.8, ty - uy * hl * 0.8), 1)
        mx, my = tx - ux * hl * 1.25, ty - uy * hl * 1.25
        pygame.draw.polygon(canvas, col, [(mx, my), (mx - ux * r * 0.9 + px * r * 0.32, my - uy * r * 0.9 + py * r * 0.32), (mx - ux * r * 0.9 - px * r * 0.08, my - uy * r * 0.9 - py * r * 0.08)])
    else:                                               # archer: recurve bow held forward
        bx = ix + f * int(r * 1.15)
        bh = int(r * 1.15)
        pygame.draw.lines(canvas, (150, 108, 58), False, [(bx - f * max(1, r // 6), iy - bh), (bx + f * max(2, r // 3), iy - bh // 2),
                                                          (bx + f * max(2, r // 2), iy), (bx + f * max(2, r // 3), iy + bh // 2), (bx - f * max(1, r // 6), iy + bh)], max(2, r // 5))
        pygame.draw.line(canvas, (232, 232, 220), (bx - f * max(1, r // 6), iy - bh), (bx - f * max(1, r // 6), iy + bh), 1)
        pygame.draw.line(canvas, (230, 225, 200), (bx - f * max(1, r // 6), iy), (bx + f * int(r * 0.9), iy), 1)
        fs = (ix + f * int(r * 0.7), iy - int(r * 0.45))
        pygame.draw.line(canvas, sleeve, fs, (bx, iy - 1), max(2, r // 4))
    if kind != "Archers":
        fs = (ix + f * int(r * 0.7), iy - int(r * 0.45))
        pygame.draw.line(canvas, sleeve, fs, (ix + f * int(r * 0.9), iy), max(2, r // 4))
        model_shield(u, ix, iy, r, col, f, stier, sq_)
    model_head(u, ix, hy, hr, f, ht, hq, col, hood=(kind == "Archers" and ht == 0))
    if aq == 2:
        pygame.draw.circle(canvas, COLORS["gold"], (ix, iy - int(r * 0.15)), max(1, r // 6))

def model_horse(u, ix, iy, r, col, acol, dark):
    f = u.face
    atier, aq = u.kit["armor"]
    ht, hq = u.kit["helm"]
    stier, sq_ = u.kit["shield"]
    wt, wq = u.kit["weapon"]
    coat = HORSE_COATS[(hash(u.name or "") if getattr(u, "name", None) else id(u)) % len(HORSE_COATS)]
    dk = _lt(coat, 0.6)
    lt = _lt(coat, 1.22)
    ph = u.x * 0.2 + u.y * 0.12
    lwid = max(2, int(r * 0.3))
    # legs (far pair first, then near pair), each with a knee
    for pair, (hxo, off) in enumerate(((-0.95, 0.0), (0.95, 1.6), (-0.7, 3.1), (0.7, 4.7))):
        lx = ix + f * int(r * hxo)
        s_ = math.sin(ph + off) * 0.55 * r
        knee = (lx + int(s_ * 0.45), iy + int(r * 0.95))
        hoof = (lx + int(s_), iy + int(r * 1.5))
        c = dk if pair < 2 else coat
        pygame.draw.line(canvas, c, (lx, iy + int(r * 0.4)), knee, lwid)
        pygame.draw.line(canvas, c, knee, hoof, max(1, lwid - 1))
        pygame.draw.circle(canvas, (36, 30, 28), hoof, max(1, int(r * 0.2)))
    # tail
    tl = math.sin(ph * 0.7) * 0.3 * r
    pygame.draw.lines(canvas, dk, False, [(ix - f * int(r * 1.45), iy - int(r * 0.2)), (ix - f * int(r * 1.9), iy + int(r * 0.2) + int(tl)),
                                           (ix - f * int(r * 1.95), iy + int(r * 0.9))], max(2, r // 3))
    # body: barrel, haunch and chest
    pygame.draw.ellipse(canvas, coat, (ix - int(r * 1.5), iy - int(r * 0.7), int(r * 3.0), int(r * 1.3)))
    pygame.draw.ellipse(canvas, lt, (ix - int(r * 1.0), iy - int(r * 0.62), int(r * 1.8), int(r * 0.5)))
    pygame.draw.ellipse(canvas, dark, (ix - int(r * 1.5), iy - int(r * 0.7), int(r * 3.0), int(r * 1.3)), 1)
    # barding / caparison in team colours for armoured knights
    if atier >= 3:
        cap = [(ix - int(r * 1.0), iy - int(r * 0.2)), (ix + int(r * 1.0), iy - int(r * 0.2)), (ix + int(r * 0.9), iy + int(r * 0.75)), (ix - int(r * 0.9), iy + int(r * 0.75))]
        pygame.draw.polygon(canvas, col, cap)
        pygame.draw.polygon(canvas, COLORS["gold"], cap, 1)
    else:
        pygame.draw.ellipse(canvas, col, (ix - int(r * 0.55), iy - int(r * 0.75), int(r * 1.1), int(r * 0.45)))   # saddle blanket
    # neck, mane, head
    nb = (ix + f * int(r * 1.05), iy - int(r * 0.35))
    nt = (ix + f * int(r * 1.6), iy - int(r * 1.15))
    pygame.draw.line(canvas, coat, nb, nt, max(3, int(r * 0.7)))
    pygame.draw.line(canvas, dk, (nb[0] - f * max(1, r // 5), nb[1] - max(1, r // 5)), (nt[0] - f * max(1, r // 5), nt[1] - max(1, r // 6)), max(2, r // 4))
    hd = (nt[0] + f * int(r * 0.45), nt[1] + int(r * 0.12))
    pygame.draw.ellipse(canvas, coat, (hd[0] - int(r * 0.45), hd[1] - int(r * 0.22), int(r * 0.9), int(r * 0.5)))
    pygame.draw.ellipse(canvas, lt, (hd[0] + f * int(r * 0.12) - int(r * 0.25), hd[1] - int(r * 0.02), int(r * 0.5), int(r * 0.3)))
    pygame.draw.polygon(canvas, dk, [(nt[0] - f * 1, nt[1] - int(r * 0.2)), (nt[0] - f * max(1, r // 4), nt[1] - int(r * 0.55)), (nt[0] + f * max(1, r // 5), nt[1] - int(r * 0.25))])
    pygame.draw.circle(canvas, (20, 18, 18), (hd[0] + f * max(1, r // 6), hd[1] - max(1, r // 8)), max(1, r // 9))
    if atier >= 4:                                       # chamfron
        pygame.draw.ellipse(canvas, acol, (hd[0] - int(r * 0.2), hd[1] - int(r * 0.2), int(r * 0.55), int(r * 0.32)))
    # rider
    ry = iy - int(r * 0.95)
    pygame.draw.polygon(canvas, col, [(ix - int(r * 0.42), ry - int(r * 0.4)), (ix + int(r * 0.42), ry - int(r * 0.4)), (ix + int(r * 0.34), ry + int(r * 0.5)), (ix - int(r * 0.34), ry + int(r * 0.5))])
    if atier > 0:
        pygame.draw.ellipse(canvas, acol, (ix - int(r * 0.34), ry - int(r * 0.35), int(r * 0.68), int(r * 0.7)))
        pygame.draw.line(canvas, _lt(acol, 1.4), (ix - int(r * 0.12), ry - int(r * 0.3)), (ix - int(r * 0.12), ry + int(r * 0.2)), 1)
    pygame.draw.polygon(canvas, dark, [(ix - int(r * 0.42), ry - int(r * 0.4)), (ix + int(r * 0.42), ry - int(r * 0.4)), (ix + int(r * 0.34), ry + int(r * 0.5)), (ix - int(r * 0.34), ry + int(r * 0.5))], 1)
    # lance with pennon, and a shield on the near arm
    gx, gy = ix + f * int(r * 0.35), ry
    lx, ly = ix + f * int(r * 3.2), ry - int(r * 0.45)
    pygame.draw.line(canvas, (150, 112, 64), (ix - f * int(r * 0.9), ry + int(r * 0.5)), (lx, ly), max(2, r // 4))
    pygame.draw.polygon(canvas, qshade((min(235, 150 + wt * 16),) * 3, wq), [(lx, ly), (lx - f * int(r * 0.7), ly - int(r * 0.16)), (lx - f * int(r * 0.7), ly + int(r * 0.16))])
    pygame.draw.polygon(canvas, col, [(lx - f * int(r * 0.8), ly), (lx - f * int(r * 1.6), ly - int(r * 0.22) + int(math.sin(ph) * 2)), (lx - f * int(r * 1.6), ly + int(r * 0.3))])
    pygame.draw.line(canvas, sleeve_col(acol, col, atier), (ix + f * int(r * 0.3), ry - int(r * 0.2)), (gx, gy), max(2, r // 4))
    if stier > 0:
        sc = qshade(SHIELD_COL[stier], sq_)
        pygame.draw.polygon(canvas, sc, [(ix - f * int(r * 0.2) - int(r * 0.35), ry - int(r * 0.2)), (ix - f * int(r * 0.2) + int(r * 0.35), ry - int(r * 0.2)), (ix - f * int(r * 0.2) + int(r * 0.3), ry + int(r * 0.4)), (ix - f * int(r * 0.2), ry + int(r * 0.7)), (ix - f * int(r * 0.2) - int(r * 0.3), ry + int(r * 0.4))])
        pygame.draw.circle(canvas, col, (ix - f * int(r * 0.2), ry + int(r * 0.1)), max(1, r // 6))
    model_head(u, ix, ry - int(r * 0.78), max(2, int(r * 0.4)), f, ht, hq, col)

def sleeve_col(acol, col, atier):
    return acol if atier >= 3 else _lt(col, 0.8)

def draw_model(u, ix, iy, r, col, acol, dark):
    if u.kind == "Cavalry":
        model_horse(u, ix, iy, r, col, acol, dark)
    else:
        model_foot(u, ix, iy, r, col, acol, dark)

# -------------------- 0.7.0: WORLD ATLAS (world / continent / territory) --------
# A grand atlas of 16 continents. Continent data is generated on first open and kept
# separate; only the open level is drawn. Valdoria is the live campaign map.

ATLAS_KINGDOMS = [
    ("Valoria", (70, 110, 200), "Heavy infantry, shield walls, endurance"),
    ("Aurelion", (225, 190, 60), "Heavy cavalry, flanking, charges"),
    ("Eldoria", (70, 165, 90), "Longbows, retreating archers, defensive positions"),
    ("Dravenn", (150, 80, 160), "Spears, pikes, halberds, anti-cavalry discipline"),
    ("Veymark", (60, 170, 175), "Crossbows, armour-piercing, defensive firing"),
    ("Kharvos", (200, 110, 50), "Trebuchets, fortifications, siege logistics"),
    ("Rhovar", (170, 205, 80), "Fast skirmishers, ambush, feigned retreats"),
    ("Myrath", (200, 70, 90), "Elite professional army, parrying, counters"),
]
ATLAS_MINOR = [("Tribes", (140, 110, 80)), ("Nomads", (190, 160, 100)), ("Raiders", (120, 60, 60)),
               ("Outlaws", (100, 100, 100)), ("Bandits", (150, 90, 40)), ("Mercenaries", (130, 80, 130))]
ATLAS_FREE = ("Unclaimed", (112, 118, 104))

# name, biome description, terrain weights, territory count, home kingdoms
ATLAS_CONTS = [
    ("Valdoria", "Temperate plains and forests", {"plains": 5, "forest": 3, "hills": 1}, 54, [0]),
    ("Norhaven", "Frozen mountains and tundra", {"tundra": 5, "mountain": 3, "hills": 1}, 30, [5, 7]),
    ("Ashenreach", "Volcanic and rocky land", {"volcanic": 4, "rock": 4, "hills": 1}, 28, [5]),
    ("Eldermere", "Great forests and river valleys", {"forest": 6, "plains": 2, "marsh": 1}, 42, [2]),
    ("Solmara", "Deserts and dry plateaus", {"desert": 6, "plateau": 3}, 36, [1, 6]),
    ("Drakemont", "Mountain ranges and highlands", {"mountain": 5, "hills": 4, "forest": 1}, 32, [3]),
    ("Westervale", "Fertile farmland and hills", {"plains": 6, "hills": 3}, 44, [0, 2]),
    ("Kharadun", "Dry steppes and grasslands", {"steppe": 6, "plains": 2, "hills": 1}, 40, [6, 1]),
    ("Myrenth", "Marshes, lakes and wetlands", {"marsh": 6, "lake": 2, "forest": 1}, 26, [4]),
    ("Thalassor", "Coastal regions and island chains", {"coast": 5, "plains": 2, "island": 3}, 34, [4, 7]),
    ("Ostaria", "Mixed forests and plains", {"forest": 4, "plains": 4}, 40, [0, 3]),
    ("Veyrholm", "Cold coasts and rugged mountains", {"coast": 3, "mountain": 4, "tundra": 2}, 30, [7]),
    ("Caelthorn", "Dense woodland and hills", {"forest": 6, "hills": 3}, 38, [2, 5]),
    ("Rhovania", "Wide plains and river systems", {"plains": 7, "marsh": 1, "hills": 1}, 46, [6, 3]),
    ("Umberfall", "Dark forests and rocky terrain", {"forest": 4, "rock": 4, "mountain": 1}, 28, [7, 5]),
    ("Aetheris", "Remote islands, unusual geography", {"island": 6, "coast": 2, "rock": 1}, 24, [4, 1]),
]
TERR_COL = {"plains": (126, 158, 84), "forest": (62, 110, 62), "hills": (140, 140, 92), "mountain": (128, 126, 126),
            "tundra": (198, 208, 214), "volcanic": (112, 70, 62), "rock": (118, 110, 100), "desert": (214, 186, 120),
            "plateau": (184, 150, 104), "steppe": (176, 172, 96), "marsh": (84, 120, 104), "lake": (80, 130, 170),
            "coast": (150, 176, 140), "island": (110, 160, 120)}
TERR_RES = {"plains": "Grain", "forest": "Timber", "hills": "Iron", "mountain": "Stone", "tundra": "Furs", "volcanic": "Obsidian",
            "rock": "Stone", "desert": "Spice", "plateau": "Copper", "steppe": "Horses", "marsh": "Peat", "lake": "Fish",
            "coast": "Fish", "island": "Pearls"}
ATLAS_POS = {}
atlas = {"level": "world", "cont": 0, "tile": None, "data": {}, "tab": 0}

def atlas_blob_pts(i):
    rnd = random.Random(7000 + i)
    col, row = i % 4, i // 4
    cx, cy = 130 + col * 233, 165 + row * 112
    R = 40 + (ATLAS_CONTS[i][3] // 8)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for k in range(28):
        a = k / 28 * 6.2832
        rr = R * (0.72 + 0.2 * math.sin(a * 2 + ph[0]) + 0.12 * math.sin(a * 3 + ph[1]) + 0.08 * math.sin(a * 5 + ph[2]))
        pts.append((int(cx + math.cos(a) * rr * 1.25), int(cy + math.sin(a) * rr * 0.68)))
    ATLAS_POS[i] = (cx, cy)
    return pts

def atlas_owner_name(o):
    if o is None:
        return ATLAS_FREE[0]
    if o[0] == "k":
        return ATLAS_KINGDOMS[o[1]][0]
    if o[0] == "m":
        return ATLAS_MINOR[o[1]][0]
    return "Your Realm"

def atlas_owner_col(o):
    if o is None:
        return ATLAS_FREE[1]
    if o[0] == "k":
        return ATLAS_KINGDOMS[o[1]][1]
    if o[0] == "m":
        return ATLAS_MINOR[o[1]][1]
    return COLORS["player"]

def atlas_gen(i):
    name, desc, tw, count, homes = ATLAS_CONTS[i]
    rnd = random.Random(9100 + i)
    cols = max(4, int(math.sqrt(count * 1.5)))
    rows = max(3, (count + cols - 1) // cols)
    if i == 0:
        cols, rows = MAP_W, MAP_H
    cells = {}
    if i == 0:
        for y in range(rows):
            for x in range(cols):
                cells[(x, y)] = None
    else:
        cx, cy = (cols - 1) / 2, (rows - 1) / 2
        cand = sorted(((x, y) for y in range(rows) for x in range(cols)),
                      key=lambda p: ((p[0] - cx) / cols) ** 2 + ((p[1] - cy) / rows) ** 2 + rnd.uniform(0, 0.05))
        for p in cand[:count]:
            cells[p] = None
    terr = list(tw.keys())
    wts = [tw[k] for k in terr]
    seeds = {}
    for p in cells:
        t = rnd.choices(terr, wts)[0]
        if t in ("island", "lake") and rnd.random() < 0.3:
            t = terr[0]
        nb = sum(1 for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if q in cells)
        res = TERR_RES.get(t, "Grain")
        cells[p] = {"terrain": t, "res": res, "owner": None, "city": None, "river": rnd.random() < 0.18 and t not in ("mountain", "lake"),
                    "gar": 0, "nb": nb, "rich": rnd.randint(1, 5)}
    keys = list(cells.keys())
    # kingdom heartlands by nearest seed
    kseeds = []
    for h in homes:
        kseeds.append(("k", h, rnd.choice(keys)))
    mseeds = [("m", rnd.randrange(len(ATLAS_MINOR)), rnd.choice(keys)) for _ in range(max(2, count // 9))]
    for p in keys:
        best, bd = None, 1e9
        for kind, idx, sp in kseeds + mseeds:
            d = (p[0] - sp[0]) ** 2 + (p[1] - sp[1]) ** 2 + rnd.uniform(0, 3)
            if kind == "m":
                d = d * 2.4 + 1.5
            if d < bd:
                bd, best = d, (kind, idx)
        lim = 5.5 if best[0] == "k" else 2.6
        cells[p]["owner"] = best if bd < lim * lim * 0.8 + 3 else None
    for kind, idx, sp in kseeds:
        c = cells[sp]
        c["owner"] = (kind, idx)
        c["city"] = "castle"
        c["gar"] = rnd.randint(40, 90)
    for p in keys:
        c = cells[p]
        if c["city"] is None and c["owner"] and rnd.random() < 0.3:
            c["city"] = rnd.choice(["village", "village", "town", "fort"])
        c["gar"] = c["gar"] or (rnd.randint(8, 40) if c["owner"] else 0)
    return {"cols": cols, "rows": rows, "cells": cells, "year": year}

def atlas_cont(i):
    d = atlas["data"].get(i)
    if d is None:
        d = atlas["data"][i] = atlas_gen(i)
    if i != 0:
        steps = min(25, year - d["year"])
        for _ in range(max(0, steps)):
            atlas_drift(d, i)
        d["year"] = year
    return d

def atlas_drift(d, i):
    rnd = random.Random(31 * i + d["year"] * 977 + 5)
    cells = d["cells"]
    for _ in range(2):
        p = rnd.choice(list(cells.keys()))
        c = cells[p]
        if c["owner"] is None:
            continue
        q = (p[0] + rnd.choice((-1, 0, 1)), p[1] + rnd.choice((-1, 0, 1)))
        t = cells.get(q)
        if t and t["owner"] != c["owner"] and (t["owner"] is None or c["gar"] > t["gar"] * 1.3):
            t["owner"] = c["owner"]
            t["gar"] = max(6, c["gar"] // 3)
    d["year"] += 1

def atlas_tile_owner(i, p, c):
    if i == 0:
        t = territories[p[1]][p[0]]
        if t["owner"] == 1:
            return ("p", 0)
        f = t.get("faction")
        if f in [m[0] for m in ATLAS_MINOR]:
            return ("m", [m[0] for m in ATLAS_MINOR].index(f))
        if t["owner"] == 0 and not f:
            return None
        return ("k", 4 + (t.get("house") or 0) % 4 if isinstance(t.get("house"), int) else 1)
    return c["owner"]

def atlas_geom(i):
    d = atlas_cont(i)
    area = pygame.Rect(16, 100, 690, 450)
    cs = int(min(area.w / d["cols"], area.h / d["rows"]))
    ox = area.x + (area.w - cs * d["cols"]) // 2
    oy = area.y + (area.h - cs * d["rows"]) // 2
    return d, cs, ox, oy

def draw_atlas_world():
    canvas.fill((38, 66, 96))
    for gx in range(0, 960, 60):
        pygame.draw.line(canvas, (46, 76, 108), (gx, 60), (gx, 600), 1)
    for gy in range(60, 600, 60):
        pygame.draw.line(canvas, (46, 76, 108), (0, gy), (960, gy), 1)
    draw_topbar()
    draw_text("WORLD ATLAS - SELECT A CONTINENT", 25, 62, COLORS["gold"])
    for i in range(16):
        pts = atlas_blob_pts(i)
        # dominant owner colour
        d = atlas_cont(i)
        tally = {}
        for p, c in d["cells"].items():
            o = atlas_tile_owner(i, p, c)
            tally[o] = tally.get(o, 0) + 1
        dom = max(tally.items(), key=lambda kv: kv[1])[0]
        base = TERR_COL[max(ATLAS_CONTS[i][2], key=ATLAS_CONTS[i][2].get)]
        pygame.draw.polygon(canvas, shade(base, 0.9), pts)
        pygame.draw.polygon(canvas, (24, 36, 30), pts, 2)
        cx, cy = ATLAS_POS[i]
        draw_text(ATLAS_CONTS[i][0], cx - len(ATLAS_CONTS[i][0]) * 4, cy - 8, (255, 250, 220), SMALL)
        pygame.draw.circle(canvas, atlas_owner_col(dom), (cx, cy + 14), 5)
        pygame.draw.circle(canvas, (20, 20, 20), (cx, cy + 14), 5, 1)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        buttons["AT_C:%d" % i] = pygame.Rect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    draw_text("Tap a continent. Dots show the strongest power there.", 25, 574, (220, 230, 240), TINY)
    button("AT_MAP", "CAMPAIGN MAP", 790, 560, 150, 34, COLORS["panel2"], TINY)

def atlas_legend(x, y):
    draw_text("POWERS", x, y, COLORS["gold"], SMALL)
    y += 22
    for k, (n, c, d) in enumerate(ATLAS_KINGDOMS):
        pygame.draw.rect(canvas, c, (x, y + 3, 10, 10))
        draw_text(n, x + 15, y, (235, 235, 225), TINY)
        y += 15
    for n, c in ATLAS_MINOR + [ATLAS_FREE]:
        pygame.draw.rect(canvas, c, (x, y + 3, 10, 10))
        draw_text(n, x + 15, y, (190, 195, 185), TINY)
        y += 15

def draw_atlas_cont():
    i = atlas["cont"]
    canvas.fill((46, 58, 50))
    draw_topbar()
    name, desc = ATLAS_CONTS[i][0], ATLAS_CONTS[i][1]
    draw_text("%s - %s" % (name.upper(), desc), 25, 62, COLORS["gold"])
    d, cs, ox, oy = atlas_geom(i)
    cells = d["cells"]
    for p, c in cells.items():
        r = pygame.Rect(ox + p[0] * cs, oy + p[1] * cs, cs, cs)
        o = atlas_tile_owner(i, p, c)
        base = TERR_COL.get(c["terrain"], (120, 120, 120)) if i != 0 else TERR_COL.get(territories[p[1]][p[0]].get("terrain", "plains"), (120, 150, 90))
        pygame.draw.rect(canvas, base, r)
        pygame.draw.rect(canvas, shade(atlas_owner_col(o), 1.0), r.inflate(-cs // 3, -cs // 3), 0 if o else 1)
        pygame.draw.rect(canvas, base, r.inflate(-cs // 2 - 2, -cs // 2 - 2))
        if c["river"]:
            pygame.draw.line(canvas, (90, 150, 210), (r.centerx - cs // 4, r.y), (r.centerx + cs // 5, r.bottom), 2)
        if c["city"] or (i == 0 and (p == CAPITAL)):
            kind = "castle" if p == CAPITAL and i == 0 else c["city"]
            pygame.draw.rect(canvas, (230, 225, 205), (r.centerx - 4, r.centery - 4, 9, 9))
            if kind in ("castle", "fort"):
                pygame.draw.rect(canvas, (60, 50, 40), (r.centerx - 5, r.centery - 6, 3, 3))
                pygame.draw.rect(canvas, (60, 50, 40), (r.centerx + 3, r.centery - 6, 3, 3))
            pygame.draw.rect(canvas, (40, 30, 24), (r.centerx - 4, r.centery - 4, 9, 9), 1)
        pygame.draw.rect(canvas, (26, 30, 26), r, 1)
        buttons["AT_T:%d,%d" % p] = r
    for p, c in cells.items():                                   # kingdom borders
        o = atlas_tile_owner(i, p, c)
        for dx, dy in ((1, 0), (0, 1)):
            q = (p[0] + dx, p[1] + dy)
            if q in cells and atlas_tile_owner(i, q, cells[q]) != o:
                if dx:
                    a, b = (ox + q[0] * cs, oy + p[1] * cs), (ox + q[0] * cs, oy + p[1] * cs + cs)
                else:
                    a, b = (ox + p[0] * cs, oy + q[1] * cs), (ox + p[0] * cs + cs, oy + q[1] * cs)
                pygame.draw.line(canvas, (20, 16, 14), a, b, 3)
    if i == 0:
        for lg in (legions if "legions" in globals() else []):
            pass
    panel((716, 90, 232, 480), (34, 38, 36))
    atlas_legend(724, 98)
    own = {}
    for p, c in cells.items():
        n = atlas_owner_name(atlas_tile_owner(i, p, c))
        own[n] = own.get(n, 0) + 1
    draw_text("%d territories" % len(cells), 724, 418, (235, 235, 225), TINY)
    yy = 434
    for n, v in sorted(own.items(), key=lambda kv: -kv[1])[:6]:
        draw_text("%s: %d" % (n, v), 724, yy, (200, 205, 195), TINY)
        yy += 14
    button("AT_BACK", "< WORLD", 25, 560, 110, 34, COLORS["panel2"], SMALL)
    draw_text("Tap a territory for details. Thick lines are borders.", 150, 570, (215, 220, 210), TINY)

def atlas_k_info(o):
    if o and o[0] == "k":
        return ATLAS_KINGDOMS[o[1]][2]
    if o and o[0] == "m":
        return "Minor faction: can be conquered, hired, bribed or allied with"
    return ""

def draw_atlas_terr():
    i = atlas["cont"]
    p = atlas["tile"]
    d, cs, ox, oy = atlas_geom(i)
    c = d["cells"][p]
    o = atlas_tile_owner(i, p, c)
    rt = territories[p[1]][p[0]] if i == 0 else None
    terr = rt.get("terrain", "plains") if rt else c["terrain"]
    canvas.fill((42, 46, 42))
    draw_topbar()
    draw_text("%s %d,%d - %s" % (ATLAS_CONTS[i][0], p[0] + 1, p[1] + 1, terr.upper()), 25, 62, COLORS["gold"])
    view = pygame.Rect(20, 90, 600, 440)
    base = TERR_COL.get(terr, (120, 150, 90))
    pygame.draw.rect(canvas, base, view)
    rnd = random.Random(p[0] * 131 + p[1] * 17 + i * 7919)
    for _ in range(140):
        x, y = rnd.randint(view.x + 6, view.right - 6), rnd.randint(view.y + 6, view.bottom - 6)
        if terr in ("forest",):
            pygame.draw.circle(canvas, (36, 84, 44), (x, y), rnd.randint(7, 12))
            pygame.draw.circle(canvas, (52, 108, 58), (x - 2, y - 2), 4)
        elif terr in ("mountain", "rock", "hills", "volcanic"):
            h = rnd.randint(10, 24)
            pygame.draw.polygon(canvas, shade(base, 0.7), [(x - h, y + h // 2), (x, y - h), (x + h, y + h // 2)])
            pygame.draw.polygon(canvas, shade(base, 1.15), [(x - h // 3, y - h // 3), (x, y - h), (x + h // 4, y - h // 2)])
        elif terr in ("marsh", "lake"):
            pygame.draw.ellipse(canvas, (70, 130, 170) if terr == "lake" or rnd.random() < 0.5 else (62, 96, 80), (x, y, rnd.randint(14, 36), rnd.randint(6, 12)))
        else:
            pygame.draw.line(canvas, shade(base, 0.8), (x, y), (x + 2, y - 5), 1)
    if c["river"]:
        pts = [(view.x + 120 + int(math.sin(k / 3.0) * 40), view.y + k * 22) for k in range(21)]
        pygame.draw.lines(canvas, (84, 148, 206), False, pts, 8)
    cx, cy = view.center
    pygame.draw.line(canvas, (160, 126, 82), (view.x, cy + 60), (cx, cy), 6)       # roads to neighbours
    pygame.draw.line(canvas, (160, 126, 82), (cx, cy), (view.right, cy - 50), 6)
    if (p[0], p[1] + 1) in d["cells"]:
        pygame.draw.line(canvas, (160, 126, 82), (cx, cy), (cx + 30, view.bottom), 5)
    for k in range(int(c["rich"])):                                              # resource nodes
        rx, ry = view.x + 60 + k * 90, view.bottom - 50
        pygame.draw.circle(canvas, (230, 200, 90), (rx, ry), 9)
        pygame.draw.circle(canvas, (60, 40, 20), (rx, ry), 9, 1)
    cityk = c["city"] or ("castle" if (i == 0 and p == CAPITAL) else None)
    if cityk:
        w = {"village": 40, "town": 70, "fort": 60, "castle": 90}[cityk]
        pygame.draw.rect(canvas, (206, 196, 170), (cx - w // 2, cy - w // 3, w, w * 2 // 3))
        pygame.draw.rect(canvas, (70, 50, 40), (cx - w // 2, cy - w // 3, w, w * 2 // 3), 2)
        for tx in (-1, 1):
            pygame.draw.rect(canvas, (170, 160, 140), (cx + tx * w // 2 - 6, cy - w // 3 - 12, 12, w * 2 // 3 + 12))
            pygame.draw.polygon(canvas, atlas_owner_col(o), [(cx + tx * w // 2 - 7, cy - w // 3 - 12), (cx + tx * w // 2 + 7, cy - w // 3 - 12), (cx + tx * w // 2, cy - w // 3 - 24)])
    for k in range(min(5, c["gar"] // 12)):
        pygame.draw.circle(canvas, atlas_owner_col(o), (cx - 40 + k * 20, cy + 70), 6)
        pygame.draw.circle(canvas, (20, 20, 20), (cx - 40 + k * 20, cy + 70), 6, 1)
    pygame.draw.rect(canvas, (20, 20, 18), view, 2)
    panel((634, 90, 316, 440), (34, 38, 36))
    tabs = ["ECONOMY", "MILITARY", "BUILD", "LOGISTICS"]
    for k, tname in enumerate(tabs):
        button("AT_TAB:%d" % k, tname, 640 + (k % 2) * 154, 96 + (k // 2) * 30, 150, 26,
               COLORS["green"] if atlas["tab"] == k else COLORS["panel2"], TINY)
    lines = ["Owner: %s" % atlas_owner_name(o), "Terrain: %s" % terr, ""]
    tab = atlas["tab"]
    if rt:
        rich = c["rich"] = 1 + (rt.get("level", 1) if isinstance(rt.get("level", 1), int) else 1)
    if tab == 0:
        lines += ["Resource: %s (richness %d/5)" % (c["res"], c["rich"]), "Trade: %s" % ("river barges" if c["river"] else "road caravans"),
                  "Settlement: %s" % (cityk or "none"), "Tax base: ~%d gold per year" % (c["rich"] * 12 + (30 if cityk else 0))]
    elif tab == 1:
        lines += ["Garrison: %d soldiers" % c["gar"], "Armies here: %d" % (1 if c["gar"] > 50 else 0),
                  "Doctrine: %s" % (atlas_k_info(o) or "none")]
        if rt:
            lines.append("Raid timer: %s" % ("under raid" if rt.get("raid", 0) > 0 else "calm"))
    elif tab == 2:
        lines += ["Build options by settlement:", " village > town > fort > castle", "Current: %s" % (cityk or "empty ground"),
                  "Roads: %d connected" % (sum(1 for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if q in d["cells"]))]
    else:
        lines += ["Supply route: %s" % ("river and road" if c["river"] else "road only"),
                  "Neighbouring lands: %d" % c["nb"], "Blockade risk: %s" % ("high" if terr in ("mountain", "marsh") else "low")]
    yy = 160
    for ln in lines:
        for w_ in wrap_text(ln, 36):
            draw_text(w_, 642, yy, (232, 232, 220), TINY)
            yy += 16
    if i == 0:
        button("AT_OPEN", "OPEN ON CAMPAIGN MAP", 642, 484, 300, 36, COLORS["red"], SMALL)
    else:
        draw_text("Distant land - reach it by conquest later.", 642, 492, (200, 200, 180), TINY)
    button("AT_BACK", "< CONTINENT", 642, 440, 300, 34, COLORS["panel2"], SMALL)

def draw_atlas():
    lv = atlas["level"]
    if lv == "world":
        draw_atlas_world()
    elif lv == "cont":
        draw_atlas_cont()
    else:
        draw_atlas_terr()

def atlas_button(key):
    global state, selected_tile
    if key == "AT_OPEN_ATLAS":
        state = "ATLAS"
        atlas["level"] = "world"
        return True
    if state != "ATLAS":
        return False
    if key.startswith("AT_C:"):
        atlas["cont"] = int(key[5:])
        atlas["level"] = "cont"
        return True
    if key.startswith("AT_T:"):
        x, y = key[5:].split(",")
        atlas["tile"] = (int(x), int(y))
        atlas["level"] = "terr"
        return True
    if key.startswith("AT_TAB:"):
        atlas["tab"] = int(key[7:])
        return True
    if key == "AT_BACK":
        atlas["level"] = "cont" if atlas["level"] == "terr" else "world"
        return True
    if key == "AT_MAP":
        state = "MAP"
        return True
    if key == "AT_OPEN":
        selected_tile = atlas["tile"]
        state = "MAP"
        return True
    return False

_draw_world_map_old = draw_world_map

def draw_world_map():
    _draw_world_map_old()
    button("AT_OPEN_ATLAS", "WORLD ATLAS", 848, 62, 108, 28, COLORS["blue"], TINY)

# -------------------- 0.7.1: HORSE, LIFE, GROUND, STRUCTURES ------------------

def model_horse(u, ix, iy, r, col, acol, dark):
    f = u.face
    atier, aq = u.kit["armor"]
    ht, hq = u.kit["helm"]
    stier, sq_ = u.kit["shield"]
    wt, wq = u.kit["weapon"]
    seed = (hash(u.name or "") if getattr(u, "name", None) else id(u))
    coat = HORSE_COATS[seed % len(HORSE_COATS)]
    dk = _lt(coat, 0.62)
    lt = _lt(coat, 1.2)
    maneC = _lt(coat, 0.45) if seed % 3 else (225, 220, 205)
    now = pygame.time.get_ticks() / 1000.0
    ph = u.x * 0.2 + u.y * 0.12
    r = max(3, int(r * 0.72))                                  # horses were too big: scaled down

    def P(dx, dy):
        return (int(ix + f * dx * r), int(iy + dy * r))

    def PL(pts):
        return [P(a, b) for a, b in pts]

    lw1, lw2 = max(2, int(r * 0.42)), max(2, int(r * 0.26))
    sock = seed % 2 == 0

    def leg(hx, off, front, far):
        s = math.sin(ph + off)
        lift = max(0.0, math.cos(ph + off))
        hip = P(hx, 0.25)
        hoof = P(hx + 0.75 * s, 1.55 - 0.5 * lift)
        mid = ((hip[0] + hoof[0]) // 2, (hip[1] + hoof[1]) // 2)
        kn = (mid[0] + int(f * r * (0.16 if front else -0.2)), mid[1] - int(0.08 * r * lift))
        c = dk if far else coat
        pygame.draw.line(canvas, c, hip, kn, lw1)
        pygame.draw.line(canvas, c, kn, hoof, lw2)
        if sock:
            pygame.draw.line(canvas, (230, 226, 214), (hoof[0], hoof[1] - int(r * 0.28)), hoof, lw2)
        pygame.draw.ellipse(canvas, (34, 30, 28), (hoof[0] - max(2, lw2 // 2 + 1), hoof[1] - 1, max(3, lw2 + 2), max(2, lw2 // 2 + 1)))

    leg(0.55, 0.9, True, True)
    leg(-1.3, 4.0, False, True)
    # tail
    sw = math.sin(ph * 0.8 + now * 3.0) * 0.28
    pygame.draw.polygon(canvas, dk, PL([(-1.5, -0.5), (-1.95, -0.2 + sw), (-2.25, 0.65 + sw), (-1.95, 0.8 + sw * 1.3), (-1.7, 0.2), (-1.42, -0.05)]))
    pygame.draw.line(canvas, maneC, P(-1.6, -0.35), P(-2.15, 0.7 + sw), max(1, r // 6))
    # body
    pygame.draw.circle(canvas, coat, P(-0.95, -0.12), max(3, int(r * 0.68)))
    pygame.draw.circle(canvas, coat, P(0.72, -0.05), max(3, int(r * 0.62)))
    pygame.draw.polygon(canvas, coat, PL([(-0.95, -0.8), (0.72, -0.68), (0.72, 0.55), (-0.95, 0.56)]))
    pygame.draw.ellipse(canvas, lt, (min(P(-1.1, -0.8)[0], P(0.5, -0.8)[0]), P(0, -0.82)[1], int(1.6 * r), max(2, int(r * 0.38))))
    pygame.draw.polygon(canvas, dk, PL([(-1.1, 0.4), (0.9, 0.42), (0.7, 0.6), (-0.9, 0.62)]))
    pygame.draw.circle(canvas, lt, P(-1.05, -0.35), max(2, int(r * 0.2)))        # haunch shine
    # covering: caparison for armoured knights, blanket for the rest
    if atier >= 3:
        cp = PL([(-0.95, -0.7), (0.62, -0.62), (0.66, 0.5), (0.4, 0.82), (0.15, 0.55), (-0.1, 0.82), (-0.35, 0.55), (-0.6, 0.82), (-0.9, 0.5)])
        pygame.draw.polygon(canvas, col, cp)
        pygame.draw.polygon(canvas, COLORS["gold"], cp, 1)
        pygame.draw.line(canvas, _lt(col, 1.3), P(-0.9, -0.5), P(0.6, -0.45), max(1, r // 6))
    else:
        pygame.draw.polygon(canvas, col, PL([(-0.62, -0.78), (0.3, -0.76), (0.34, -0.15), (-0.66, -0.15)]))
        pygame.draw.line(canvas, _lt(col, 1.3), P(-0.64, -0.17), P(0.32, -0.17), 1)
    leg(0.8, 0.0, True, False)
    leg(-1.05, 3.1, False, False)
    # neck, mane, head
    pygame.draw.polygon(canvas, coat, PL([(0.55, -0.7), (0.95, -1.1), (1.42, -1.55), (1.8, -1.35), (1.5, -0.8), (1.15, 0.1), (0.7, 0.15)]))
    pygame.draw.polygon(canvas, maneC, PL([(0.5, -0.72), (0.9, -1.18), (1.36, -1.72), (1.5, -1.6), (1.28, -1.3), (0.98, -0.95), (0.7, -0.6)]))
    hdp = PL([(1.38, -1.62), (1.68, -1.58), (2.2, -0.98), (2.3, -0.78), (2.08, -0.66), (1.72, -0.98), (1.52, -1.0)])
    pygame.draw.polygon(canvas, coat, hdp)
    pygame.draw.polygon(canvas, lt, PL([(1.7, -1.5), (2.18, -0.98), (2.28, -0.8), (2.1, -0.74), (1.78, -1.2)]))
    pygame.draw.circle(canvas, (36, 32, 30), P(2.2, -0.78), max(1, r // 8))                       # nostril
    pygame.draw.circle(canvas, (18, 16, 16), P(1.74, -1.3), max(1, r // 8))                       # eye
    pygame.draw.polygon(canvas, dk, PL([(1.42, -1.62), (1.36, -2.0 + 0.04 * math.sin(now * 4 + seed)), (1.6, -1.65)]))   # ear
    pygame.draw.line(canvas, (88, 60, 34), P(1.64, -1.38), P(1.9, -0.9), 1)                       # bridle
    pygame.draw.line(canvas, (88, 60, 34), P(1.9, -0.9), P(2.12, -0.82), 1)
    if atier >= 4:                                                                                 # steel chamfron
        pygame.draw.polygon(canvas, acol, PL([(1.5, -1.58), (1.7, -1.55), (2.12, -1.0), (1.95, -0.96), (1.62, -1.3)]))
        pygame.draw.line(canvas, _lt(acol, 1.4), P(1.62, -1.5), P(2.0, -1.02), 1)
    # saddle
    pygame.draw.polygon(canvas, (92, 62, 36), PL([(-0.5, -0.82), (0.25, -0.8), (0.3, -0.62), (-0.55, -0.62)]))
    # rider
    seat = P(-0.12, -0.84)
    sx_, sy_ = seat
    pygame.draw.line(canvas, _lt(col, 0.55), seat, P(0.38, 0.1), max(2, int(r * 0.34)))               # thigh and calf
    pygame.draw.line(canvas, (62, 44, 30), P(0.38, 0.1), P(0.3, 0.42), max(2, int(r * 0.3)))
    tp = PL([(-0.5, -0.9), (0.28, -0.9), (0.22, -1.7), (-0.4, -1.74)])
    pygame.draw.polygon(canvas, col, tp)
    if atier > 0:
        pygame.draw.polygon(canvas, acol, PL([(-0.42, -0.98), (0.2, -0.98), (0.17, -1.62), (-0.36, -1.64)]))
        pygame.draw.line(canvas, _lt(acol, 1.4), P(-0.2, -1.5), P(-0.2, -1.05), 1)
    pygame.draw.polygon(canvas, dark, tp, 1)
    pygame.draw.line(canvas, (70, 48, 30), P(-0.46, -1.0), P(0.24, -1.0), max(1, r // 6))
    # lance (couched forward) with a pennon
    lb, lt_ = P(-0.7, -0.72), P(3.0, -1.5)
    pygame.draw.line(canvas, (150, 112, 64), lb, lt_, max(2, r // 4))
    n = max(1.0, math.hypot(lt_[0] - lb[0], lt_[1] - lb[1]))
    ux, uy = (lt_[0] - lb[0]) / n, (lt_[1] - lb[1]) / n
    hl = max(3, int(r * 0.6))
    pygame.draw.polygon(canvas, qshade((min(235, 150 + wt * 16),) * 3, wq), [(lt_[0] + ux * hl, lt_[1] + uy * hl), (lt_[0] - uy * hl * 0.3, lt_[1] + ux * hl * 0.3), (lt_[0] + uy * hl * 0.3, lt_[1] - ux * hl * 0.3)])
    fl = math.sin(now * 6 + seed) * 0.15
    pygame.draw.polygon(canvas, col, [(lt_[0] - int(ux * r * 0.3), lt_[1] - int(uy * r * 0.3)), (lt_[0] - int(ux * r * 1.5), lt_[1] - int(uy * r * 1.5) - int((0.2 + fl) * r)), (lt_[0] - int(ux * r * 1.5), lt_[1] - int(uy * r * 1.5) + int((0.25 + fl) * r))])
    pygame.draw.line(canvas, (120, 90, 60), P(0.05, -1.4), P(0.9, -1.2), max(2, r // 4))          # arm to the lance
    if stier > 0:                                                                                   # shield on the rider's back arm
        sc = qshade(SHIELD_COL[stier], sq_)
        pts = PL([(-0.5, -1.55), (-0.02, -1.55), (-0.04, -1.0), (-0.26, -0.7), (-0.48, -1.0)])
        pygame.draw.polygon(canvas, sc, pts)
        pygame.draw.polygon(canvas, _lt(sc, 0.5), pts, 1)
        pygame.draw.circle(canvas, col, P(-0.26, -1.25), max(1, r // 6))
    model_head(u, P(-0.1, -2.12)[0], P(-0.1, -2.12)[1], max(2, int(r * 0.42)), f, ht, hq, col)

# ---------- structures ----------
def draw_struct_fancy(k, r, s):
    now = pygame.time.get_ticks() / 1000.0
    h = (r.x * 7 + r.y * 13) & 255
    if k == "house":
        wall = (190 - h % 22, 158 - h % 18, 114)
        pygame.draw.rect(canvas, wall, r)
        pygame.draw.rect(canvas, _lt(wall, 0.7), (r.x, r.y + r.h * 2 // 3, r.w, r.h - r.h * 2 // 3))
        for bx in range(r.x + 3, r.right - 2, 7):
            pygame.draw.line(canvas, _lt(wall, 0.75), (bx, r.y + 2), (bx, r.bottom - 2), 1)
        pygame.draw.polygon(canvas, (146 - h % 20, 64, 50), [(r.x - 3, r.y + r.h // 2), (r.centerx, r.y - r.h // 2), (r.right + 3, r.y + r.h // 2)])
        pygame.draw.polygon(canvas, (106, 44, 36), [(r.centerx, r.y - r.h // 2), (r.right + 3, r.y + r.h // 2), (r.centerx + r.w // 6, r.y + r.h // 2)])
        pygame.draw.rect(canvas, (70, 50, 34), (r.centerx - 2, r.bottom - max(4, r.h // 3), max(4, r.w // 6), max(4, r.h // 3)))
        pygame.draw.rect(canvas, (250, 222, 130), (r.x + 4, r.y + r.h // 2 + 1, max(3, r.w // 6), max(3, r.h // 6)))
        cx_, cy_ = r.right - r.w // 4, r.y - r.h // 3
        pygame.draw.rect(canvas, (110, 104, 98), (cx_, cy_ - 2, max(3, r.w // 8), max(4, r.h // 4)))
        for i in range(3):                                         # chimney smoke
            ph = (now * 0.5 + i / 3.0 + h / 255.0) % 1.0
            pygame.draw.circle(canvas, (200 - int(60 * ph),) * 3, (int(cx_ + 2 + math.sin(ph * 6 + h) * 3 + ph * 6), int(cy_ - 4 - ph * r.h)), max(1, int(2 + ph * 3)))
        return True
    if k == "barn":
        pygame.draw.rect(canvas, (158, 72, 56), r)
        for bx in range(r.x + 3, r.right - 2, 6):
            pygame.draw.line(canvas, (126, 54, 44), (bx, r.y + 2), (bx, r.bottom - 1), 1)
        pygame.draw.polygon(canvas, (96, 70, 56), [(r.x - 3, r.y + 4), (r.centerx, r.y - r.h // 2), (r.right + 3, r.y + 4)])
        pygame.draw.rect(canvas, (232, 224, 204), (r.centerx - r.w // 6, r.bottom - r.h // 2, r.w // 3, r.h // 2), 1)
        pygame.draw.line(canvas, (232, 224, 204), (r.centerx - r.w // 6, r.bottom - r.h // 2), (r.centerx + r.w // 6, r.bottom), 1)
        pygame.draw.line(canvas, (232, 224, 204), (r.centerx + r.w // 6, r.bottom - r.h // 2), (r.centerx - r.w // 6, r.bottom), 1)
        return True
    if k == "farm":
        pygame.draw.rect(canvas, (152, 130, 72), r)
        sway = math.sin(now * 2 + h)
        for i, yy in enumerate(range(r.y + 3, r.bottom - 2, 6)):
            pygame.draw.line(canvas, (190 - i % 2 * 24, 170, 74), (r.x + 2, yy), (r.right - 2, yy + int(sway)), 2)
        pygame.draw.rect(canvas, (96, 76, 44), r, 1)
        return True
    if k == "tower":
        pygame.draw.rect(canvas, (128, 128, 124), r)
        for yy in range(r.y + 4, r.bottom - 2, 7):
            pygame.draw.line(canvas, (98, 98, 96), (r.x + 1, yy), (r.right - 1, yy), 1)
        for i in range(4):
            pygame.draw.rect(canvas, (150, 150, 146), (r.x + i * (r.w // 4), r.y - 4, max(2, r.w // 6), 5))
        pygame.draw.rect(canvas, (36, 34, 34), (r.centerx - 1, r.centery - 3, 3, 7))
        pygame.draw.rect(canvas, (84, 84, 82), r, 2)
        pygame.draw.line(canvas, (230, 230, 220), (r.centerx, r.y - 4), (r.centerx, r.y - 16), 1)
        wv = int(math.sin(now * 5 + h) * 2)
        pygame.draw.polygon(canvas, (190, 60, 50), [(r.centerx, r.y - 16), (r.centerx + 9, r.y - 13 + wv), (r.centerx, r.y - 10)])
        return True
    if k == "tent":
        pygame.draw.polygon(canvas, (150, 122, 86), [(r.x, r.bottom), (r.centerx, r.y - 5), (r.right, r.bottom)])
        pygame.draw.polygon(canvas, (116, 90, 62), [(r.centerx, r.y - 5), (r.right, r.bottom), (r.centerx + 2, r.bottom)])
        pygame.draw.line(canvas, (60, 44, 30), (r.centerx, r.y - 5), (r.centerx, r.bottom), 1)
        return True
    return False

# ---------- ground texture ----------
_gtex = {}

def ground_tex(b):
    base = ground_color(b)
    key = (b.get("name"), base, (b.get("env") or {}).get("terrain"))
    t = _gtex.get(key)
    if t is not None:
        return t
    if len(_gtex) > 3:
        _gtex.clear()
    rnd = random.Random(hash(b.get("name") or "x") & 0xffff)
    AF = (WORLD_W * WORLD_H) / float(BASE_W * BASE_H)
    s = pygame.Surface((WORLD_W, WORLD_H))
    s.fill(base)
    for _ in range(int(90 * AF)):                                         # soft patches
        c = _lt(base, rnd.choice((0.9, 0.94, 1.07, 1.12)))
        x, y, w, h = rnd.randint(-40, WORLD_W), rnd.randint(-20, WORLD_H), rnd.randint(60, 190), rnd.randint(30, 90)
        pygame.draw.ellipse(s, c, (x, y, w, h))
    pts = [(0, WORLD_H // 2 + 20)]                              # dirt track across the field
    for i in range(1, 11):
        pts.append((i * WORLD_W // 10, WORLD_H // 2 + 20 + int(math.sin(i * 0.9 + rnd.random()) * 80)))
    dirt = _lt(base, 1.25) if sum(base) < 560 else _lt(base, 0.85)
    dirt = (min(255, dirt[0] + 28), dirt[1], max(0, dirt[2] - 18))
    terr = (b.get("env") or {}).get("terrain", "plains")
    if terr == "plains":                                         # patchwork of crop fields
        for _ in range(int(9 * AF)):
            fx, fy, fw, fh = rnd.randint(0, WORLD_W - 120), rnd.randint(0, WORLD_H - 80), rnd.randint(90, 190), rnd.randint(50, 100)
            cc = rnd.choice(((176, 164, 80), (120, 150, 70), (150, 140, 70)))
            pygame.draw.rect(s, _lt(cc, 0.92), (fx, fy, fw, fh))
            for ry in range(fy + 3, fy + fh, 6):
                pygame.draw.line(s, cc, (fx, ry), (fx + fw, ry), 2)
    elif terr == "forest":                                       # leaf litter and moss
        for _ in range(int(160 * AF)):
            lx, ly = rnd.randint(0, WORLD_W), rnd.randint(0, WORLD_H)
            pygame.draw.circle(s, rnd.choice(((92, 74, 40), (110, 88, 44), (60, 84, 44))), (lx, ly), rnd.randint(2, 5))
    elif terr == "hills":                                        # dry grass and rock outcrops
        for _ in range(int(26 * AF)):
            ox_, oy_ = rnd.randint(0, WORLD_W), rnd.randint(0, WORLD_H)
            ww = rnd.randint(10, 26)
            pygame.draw.polygon(s, (128, 126, 118), [(ox_, oy_), (ox_ + ww, oy_ - ww // 2), (ox_ + ww * 2, oy_ + 2), (ox_ + ww, oy_ + ww // 2)])
            pygame.draw.polygon(s, (160, 158, 148), [(ox_, oy_), (ox_ + ww, oy_ - ww // 2), (ox_ + ww, oy_ + ww // 2)])
    elif terr == "marsh":                                        # standing water and reeds
        for _ in range(int(30 * AF)):
            wx_, wy_ = rnd.randint(0, WORLD_W), rnd.randint(0, WORLD_H)
            pygame.draw.ellipse(s, (66, 98, 104), (wx_, wy_, rnd.randint(30, 90), rnd.randint(12, 30)))
        for _ in range(int(120 * AF)):
            wx_, wy_ = rnd.randint(0, WORLD_W), rnd.randint(0, WORLD_H)
            pygame.draw.line(s, (96, 120, 70), (wx_, wy_), (wx_ + 1, wy_ - rnd.randint(5, 9)), 1)
    pygame.draw.lines(s, dirt, False, pts, 22)
    pygame.draw.lines(s, _lt(dirt, 1.1), False, pts, 6)
    for _ in range(int(700 * AF)):
        x, y = rnd.randint(2, WORLD_W - 2), rnd.randint(2, WORLD_H - 2)
        c = _lt(base, rnd.choice((0.78, 0.86, 1.18, 1.26)))
        pygame.draw.line(s, c, (x, y), (x + rnd.randint(-2, 2), y - rnd.randint(3, 6)), 1)
    for _ in range(int(60 * AF)):
        x, y = rnd.randint(2, WORLD_W - 2), rnd.randint(2, WORLD_H - 2)
        pygame.draw.circle(s, rnd.choice(((236, 214, 96), (226, 226, 230), (214, 120, 150))), (x, y), 1)
    for _ in range(int(40 * AF)):
        x, y = rnd.randint(2, WORLD_W - 2), rnd.randint(2, WORLD_H - 2)
        pygame.draw.circle(s, _lt(base, 1.35), (x, y), rnd.randint(1, 2))
    _gtex[key] = s
    return s

def draw_ground(b, ground, z, low):
    base = ground_color(b)
    pygame.draw.rect(canvas, base, ground)
    if low:
        return False
    try:
        tex = ground_tex(b)
        vis = ground.clip(FIELD)
        if vis.w <= 0 or vis.h <= 0:
            return True
        sx0 = int((vis.x - ground.x) / z)
        sy0 = int((vis.y - ground.y) / z)
        sw = min(WORLD_W - sx0, int(vis.w / z) + 2)
        sh = min(WORLD_H - sy0, int(vis.h / z) + 2)
        if sw <= 0 or sh <= 0:
            return True
        sub = tex.subsurface((max(0, sx0), max(0, sy0), sw, sh))
        canvas.blit(pygame.transform.scale(sub, (max(1, int(sw * z)), max(1, int(sh * z)))), (vis.x, vis.y))
        return True
    except Exception:
        return False

# ---------- ambient life ----------
def draw_ambient(b):
    if settings["graphics"] != "HIGH":
        return
    z = cam["zoom"]
    t = pygame.time.get_ticks() / 1000.0
    wx = b.get("weather", "Clear")
    if wx in ("Clear", "Fog"):
        for fl in range(2):                                      # flocks of birds crossing the field
            span = WORLD_W + 300
            base_x = (t * (14 + fl * 6) + fl * 480) % span - 150
            for k in range(5):
                bx = base_x - k * 22 + (k % 2) * 8
                by = 90 + fl * 190 + k * 9 + math.sin(t * 0.7 + k) * 14
                sx, sy = w2s(bx, by)
                if sx < FIELD.left or sx > FIELD.right or sy < FIELD.top or sy > FIELD.bottom:
                    continue
                wing = math.sin(t * 9 + k * 1.7) * 3 * z
                pygame.draw.line(canvas, (34, 34, 38), (int(sx - 4 * z), int(sy - wing)), (int(sx), int(sy)), 1)
                pygame.draw.line(canvas, (34, 34, 38), (int(sx), int(sy)), (int(sx + 4 * z), int(sy - wing)), 1)
    for k in range(7):                                           # drifting leaves and seeds
        lx = (t * 26 + k * 151) % (WORLD_W + 100) - 50
        ly = (k * 83 + math.sin(t * 0.9 + k) * 30 + t * 6) % WORLD_H
        sx, sy = w2s(lx, ly)
        if FIELD.left < sx < FIELD.right and FIELD.top < sy < FIELD.bottom:
            pygame.draw.circle(canvas, (206, 196, 120) if k % 2 else (150, 170, 90), (int(sx), int(sy)), max(1, int(1.4 * z)))

# -------------------- 0.7.1: ATLAS LOOKS LIKE THE ORIGINAL MAP -----------------
HOUSE_KINGDOM = {"Red March": 7, "Black Reach": 3}
KINGDOM_STYLE = {
    0: {"mix": (0.58, 0.20, 0.17, 0.05), "hp": 1.12, "dmg": 1.0, "rank": 0.3},
    1: {"mix": (0.30, 0.10, 0.15, 0.45), "hp": 1.0, "dmg": 1.12, "rank": 0.3},
    2: {"mix": (0.25, 0.10, 0.55, 0.10), "hp": 0.95, "dmg": 1.1, "rank": 0.2},
    3: {"mix": (0.25, 0.50, 0.15, 0.10), "hp": 1.05, "dmg": 1.0, "rank": 0.3},
    4: {"mix": (0.30, 0.15, 0.45, 0.10), "hp": 1.0, "dmg": 1.12, "rank": 0.2},
    5: {"mix": (0.45, 0.25, 0.25, 0.05), "hp": 1.08, "dmg": 1.0, "rank": 0.2},
    6: {"mix": (0.50, 0.05, 0.30, 0.15), "hp": 0.9, "dmg": 1.1, "rank": 0.0},
    7: {"mix": (0.60, 0.15, 0.10, 0.15), "hp": 1.05, "dmg": 1.15, "rank": 0.8},
}

def kingdom_style_for(house, base):
    k = HOUSE_KINGDOM.get(house)
    if k is None:
        return base
    s = dict(base)
    s.update(KINGDOM_STYLE[k])
    s["chief"] = ATLAS_KINGDOMS[k][0] + " Marshal"
    return s

def atlas_tile_owner(i, p, c):
    if i == 0:
        t = territories[p[1]][p[0]]
        if t["owner"] == 1:
            return ("p", 0)
        f = t.get("faction")
        names = [m[0] for m in ATLAS_MINOR]
        if f in names:
            return ("m", names.index(f))
        if f == "Kingdom":
            return ("k", HOUSE_KINGDOM.get(t.get("house"), 7))
        return None
    return c["owner"]

SYL_A = ["Ash", "Bran", "Cor", "Dun", "El", "Fen", "Gal", "Hael", "Iron", "Kel", "Lor", "Mor", "Nor", "Oak", "Pel", "Rav", "Sol", "Thorn", "Ul", "Wyn"]
SYL_B = ["ford", "wick", "holm", "dale", "mere", "gate", "stead", "crest", "vale", "moor", "haven", "burg", "field", "wood"]

def atlas_tname(i, p):
    h = (i * 7919 + p[0] * 131 + p[1] * 71) & 0xffff
    return SYL_A[h % len(SYL_A)] + SYL_B[(h >> 5) % len(SYL_B)]

ATLAS_TMAP = {"mountain": "hills", "rock": "hills", "volcanic": "hills", "plateau": "hills", "tundra": "plains", "desert": "plains",
              "steppe": "plains", "coast": "plains", "island": "plains", "lake": "marsh"}
ATLAS_BASE = {"tundra": (170, 184, 190), "desert": (190, 164, 104), "steppe": (150, 148, 84), "volcanic": (98, 66, 58),
              "mountain": (118, 116, 114), "rock": (112, 104, 94), "plateau": (160, 128, 90), "coast": (126, 150, 116),
              "island": (96, 140, 104), "lake": (70, 110, 150)}

def atlas_paint_tile(r, c, x, y, o, i):
    ter = c["terrain"]
    base = ATLAS_BASE.get(ter) or TERRAIN_COL.get(ter) or (112, 138, 78)
    fcol = atlas_owner_col(o)
    pygame.draw.rect(canvas, _mix(base, fcol, 0.42 if o else 0.0), r, border_radius=5)
    h = tile_hash(x, y, 11 + i)
    w, hh = r.w, r.h
    if ter in ("plains", "steppe"):
        for j in range(3):
            yy = r.y + int(hh * 0.58) + j * max(3, hh // 11)
            pygame.draw.line(canvas, _mix(base, (170, 160, 80), 0.5), (r.x + w // 8, yy), (r.x + w * 2 // 5, yy), 1)
    elif ter == "forest":
        for j in range(6):
            tx, ty = r.x + w // 8 + (j * 11 + h) % max(8, w * 3 // 4), r.y + int(hh * 0.52) + (j * 7 + h // 3) % max(4, hh // 3)
            pygame.draw.polygon(canvas, (30, 70, 36), [(tx - 4, ty + 5), (tx, ty - 6), (tx + 4, ty + 5)])
    elif ter in ("hills", "mountain", "rock", "plateau"):
        for j in range(2):
            bx = r.x + w // 6 + j * w // 3
            pygame.draw.polygon(canvas, _lt(base, 0.72), [(bx, r.bottom - 6), (bx + w // 6, r.bottom - hh // 2), (bx + w // 3, r.bottom - 6)])
            if ter == "mountain":
                pygame.draw.polygon(canvas, (236, 240, 244), [(bx + w // 6 - 4, r.bottom - hh // 2 + 7), (bx + w // 6, r.bottom - hh // 2), (bx + w // 6 + 4, r.bottom - hh // 2 + 7)])
    elif ter == "volcanic":
        bx = r.centerx
        pygame.draw.polygon(canvas, (70, 46, 42), [(bx - w // 4, r.bottom - 6), (bx - 5, r.y + hh // 2), (bx + 5, r.y + hh // 2), (bx + w // 4, r.bottom - 6)])
        pygame.draw.circle(canvas, (240, 110, 40), (bx, r.y + hh // 2), 3)
    elif ter in ("marsh", "lake"):
        pygame.draw.ellipse(canvas, (74, 120, 150), (r.x + w // 8, r.bottom - hh // 3, w * 2 // 3, hh // 5))
        for j in range(3):
            pygame.draw.line(canvas, (90, 130, 104), (r.x + w // 4 + j * 8, r.bottom - 6), (r.x + w // 4 + j * 8, r.bottom - 15), 1)
    elif ter == "desert":
        for j in range(3):
            pygame.draw.arc(canvas, _lt(base, 1.2), (r.x + w // 8 + j * w // 4, r.y + hh // 2 + j * 4, w // 3, hh // 5), 0, 3.14, 1)
    elif ter == "tundra":
        for j in range(4):
            pygame.draw.circle(canvas, (240, 244, 248), (r.x + w // 6 + (j * 13 + h) % max(8, w * 2 // 3), r.y + hh // 2 + (j * 7) % max(4, hh // 3)), 3)
    elif ter in ("coast", "island"):
        pygame.draw.line(canvas, (150, 200, 230), (r.x + 4, r.bottom - 8), (r.right - 4, r.bottom - 8), 2)
        pygame.draw.line(canvas, (236, 222, 170), (r.x + 4, r.bottom - 11), (r.right - 4, r.bottom - 11), 1)
    if c["river"]:
        pygame.draw.line(canvas, (88, 146, 190), (r.x, r.bottom - 8 - h % 6), (r.right, r.y + 10 + h % 10), 2)
    pygame.draw.rect(canvas, fcol, r, 2, border_radius=5)
    ck = c["city"]
    if ck:
        bx, by = r.x + w // 4, r.y + hh // 4
        if ck in ("castle", "fort"):
            pygame.draw.rect(canvas, (206, 198, 176), (bx, by + 4, 16, 10))
            for k in range(3):
                pygame.draw.rect(canvas, (206, 198, 176), (bx + k * 6, by, 4, 5))
            pygame.draw.rect(canvas, (50, 40, 34), (bx + 6, by + 8, 4, 6))
            pygame.draw.line(canvas, (230, 230, 220), (bx + 8, by), (bx + 8, by - 8), 1)
            pygame.draw.polygon(canvas, fcol, [(bx + 8, by - 8), (bx + 14 + int(math.sin(pygame.time.get_ticks() / 250.0 + x) * 1.5), by - 6), (bx + 8, by - 4)])
        else:
            for k in range(2 if ck == "village" else 3):
                hx = bx + k * 9
                pygame.draw.rect(canvas, (180, 140, 90), (hx, by + 6, 7, 6))
                pygame.draw.polygon(canvas, (150, 70, 55), [(hx - 1, by + 6), (hx + 3, by + 1), (hx + 8, by + 6)])
    draw_text(atlas_tname(i, (x, y))[:8], r.x + 3, r.bottom - 16, (250, 246, 230), TINY)

def atlas_geom(i):
    d = atlas_cont(i)
    area = pygame.Rect(16, 100, 690, 450)
    cs = int(min(area.w / d["cols"], area.h / d["rows"]))
    ox = area.x + (area.w - cs * d["cols"]) // 2
    oy = area.y + (area.h - cs * d["rows"]) // 2
    return d, cs, ox, oy

def draw_atlas_cont():
    i = atlas["cont"]
    canvas.fill((55, 68, 48))
    draw_topbar()
    name, desc = ATLAS_CONTS[i][0], ATLAS_CONTS[i][1]
    draw_text("%s - %s" % (name.upper(), desc), 25, 62, COLORS["gold"])
    d, cs, ox, oy = atlas_geom(i)
    cells = d["cells"]
    for p, c in cells.items():
        r = pygame.Rect(ox + p[0] * cs + 2, oy + p[1] * cs + 2, cs - 4, cs - 4)
        atlas_paint_tile(r, c, p[0], p[1], atlas_owner_col_key(i, p, c), i)
        buttons["AT_T:%d,%d" % p] = r
    for p, c in cells.items():                                   # roads between neighbouring settlements
        if c["city"]:
            for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)):
                cq = cells.get(q)
                if cq and cq["city"]:
                    a = (ox + p[0] * cs + cs // 2, oy + p[1] * cs + cs // 2)
                    b2 = (ox + q[0] * cs + cs // 2, oy + q[1] * cs + cs // 2)
                    pygame.draw.line(canvas, (170, 140, 96), a, b2, 3)
    now = pygame.time.get_ticks() / 1000.0
    for k in range(6):                                           # caravans on the road network
        ps = [p for p, c in cells.items() if c["city"]]
        if len(ps) < 2:
            break
        a, b2 = ps[(k * 5) % len(ps)], ps[(k * 5 + 3) % len(ps)]
        f = (now * 0.05 + k * 0.17) % 1.0
        px = ox + (a[0] + (b2[0] - a[0]) * f) * cs + cs // 2
        py = oy + (a[1] + (b2[1] - a[1]) * f) * cs + cs // 2
        pygame.draw.rect(canvas, (250, 235, 120), (int(px) - 3, int(py) - 3, 7, 7))
        pygame.draw.rect(canvas, (40, 30, 10), (int(px) - 3, int(py) - 3, 7, 7), 1)
    panel((716, 90, 232, 480), (34, 38, 36))
    atlas_legend(724, 98)
    own = {}
    for p, c in cells.items():
        n = atlas_owner_name(atlas_tile_owner(i, p, c))
        own[n] = own.get(n, 0) + 1
    draw_text("%d territories" % len(cells), 724, 418, (235, 235, 225), TINY)
    yy = 434
    for n, v in sorted(own.items(), key=lambda kv: -kv[1])[:6]:
        draw_text("%s: %d" % (n, v), 724, yy, (200, 205, 195), TINY)
        yy += 14
    button("AT_BACK", "< WORLD", 724, 520, 216, 38, COLORS["panel2"], SMALL)
    draw_text("Tap a territory for details.", 330, 66, (215, 220, 210), TINY)

def atlas_owner_col_key(i, p, c):
    return atlas_tile_owner(i, p, c)

# ---------- world level: pre-rendered parchment atlas ----------
_atlas_world = {}

def atlas_world_surface():
    s = _atlas_world.get("s")
    if s is not None:
        return s
    s = pygame.Surface((960, 600))
    s.fill((44, 78, 112))
    rnd = random.Random(99)
    for k in range(260):                                          # sea hatching
        x, y = rnd.randint(0, 960), rnd.randint(60, 600)
        pygame.draw.line(s, (54, 92, 128), (x, y), (x + rnd.randint(8, 18), y), 1)
    for gx in range(0, 960, 80):
        pygame.draw.line(s, (50, 86, 120), (gx, 60), (gx, 600), 1)
    for gy in range(60, 600, 80):
        pygame.draw.line(s, (50, 86, 120), (0, gy), (960, gy), 1)
    for i in range(16):
        pts = atlas_blob_pts(i)
        shallow = [(int(ATLAS_POS[i][0] + (px - ATLAS_POS[i][0]) * 1.12), int(ATLAS_POS[i][1] + (py - ATLAS_POS[i][1]) * 1.16)) for px, py in pts]
        pygame.draw.polygon(s, (66, 118, 148), shallow)
        pygame.draw.polygon(s, (230, 218, 170), [(int(ATLAS_POS[i][0] + (px - ATLAS_POS[i][0]) * 1.04), int(ATLAS_POS[i][1] + (py - ATLAS_POS[i][1]) * 1.06)) for px, py in pts])
        tw = ATLAS_CONTS[i][2]
        terr = list(tw.keys())
        wts = [tw[k] for k in terr]
        base = ATLAS_BASE.get(terr[0]) or TERRAIN_COL.get(terr[0]) or (112, 138, 78)
        pygame.draw.polygon(s, base, pts)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        rr = random.Random(500 + i)
        placed = 0
        tries = 0
        while placed < 90 and tries < 900:                         # terrain scatter inside the coast
            tries += 1
            px, py = rr.randint(min(xs), max(xs)), rr.randint(min(ys), max(ys))
            if not atlas_inside(pts, px, py):
                continue
            t = rr.choices(terr, wts)[0]
            placed += 1
            tc = ATLAS_BASE.get(t) or TERRAIN_COL.get(t) or base
            pygame.draw.circle(s, _lt(tc, 0.95 + 0.1 * rr.random()), (px, py), rr.randint(6, 13))
        placed = 0
        tries = 0
        while placed < 46 and tries < 900:
            tries += 1
            px, py = rr.randint(min(xs), max(xs)), rr.randint(min(ys), max(ys))
            if not atlas_inside(pts, px, py):
                continue
            t = rr.choices(terr, wts)[0]
            placed += 1
            atlas_glyph(s, t, px, py, rr)
        pygame.draw.polygon(s, (60, 46, 30), pts, 2)
        cx, cy = ATLAS_POS[i]
        for k in range(3):                                          # rivers
            a = rr.randint(0, 27)
            q0 = pts[a]
            q1 = (cx + int((q0[0] - cx) * 0.2), cy + int((q0[1] - cy) * 0.2))
            pygame.draw.lines(s, (88, 146, 190), False, [q0, ((q0[0] + q1[0]) // 2 + rr.randint(-6, 6), (q0[1] + q1[1]) // 2 + rr.randint(-6, 6)), q1], 2)
    _atlas_world["s"] = s
    return s

def atlas_inside(pts, x, y):
    ins = False
    n = len(pts)
    j = n - 1
    for k in range(n):
        xi, yi = pts[k]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / float(yj - yi + 1e-9) + xi:
            ins = not ins
        j = k
    return ins

def atlas_glyph(s, t, x, y, rr):
    if t in ("forest",):
        for k in range(2):
            pygame.draw.polygon(s, (30, 70, 36), [(x - 4 + k * 5, y + 5), (x + k * 5, y - 6), (x + 4 + k * 5, y + 5)])
    elif t in ("mountain", "rock", "hills", "plateau"):
        pygame.draw.polygon(s, (92, 88, 84), [(x - 8, y + 5), (x, y - 9), (x + 8, y + 5)])
        pygame.draw.polygon(s, (150, 146, 140), [(x, y - 9), (x + 8, y + 5), (x + 2, y + 5)])
        if t == "mountain":
            pygame.draw.polygon(s, (240, 244, 248), [(x - 2, y - 5), (x, y - 9), (x + 2, y - 5)])
    elif t == "volcanic":
        pygame.draw.polygon(s, (66, 44, 40), [(x - 9, y + 5), (x - 2, y - 7), (x + 2, y - 7), (x + 9, y + 5)])
        pygame.draw.circle(s, (240, 110, 40), (x, y - 7), 2)
    elif t in ("desert",):
        pygame.draw.arc(s, (150, 120, 70), (x - 8, y - 3, 16, 8), 0, 3.14, 2)
    elif t in ("tundra",):
        pygame.draw.circle(s, (246, 248, 250), (x, y), 3)
    elif t in ("marsh", "lake"):
        pygame.draw.ellipse(s, (70, 120, 160), (x - 7, y - 3, 14, 6))
    elif t in ("plains", "steppe", "coast", "island"):
        pygame.draw.line(s, (92, 120, 62), (x, y), (x - 2, y - 5), 1)
        pygame.draw.line(s, (92, 120, 62), (x, y), (x + 2, y - 5), 1)

def draw_atlas_world():
    canvas.blit(atlas_world_surface(), (0, 0))
    now = pygame.time.get_ticks() / 1000.0
    for k in range(18):                                           # sparkling waves
        x = (k * 97 + now * 6) % 960
        y = 70 + (k * 53) % 520
        pygame.draw.line(canvas, (130, 176, 206), (int(x), y), (int(x) + 9, y), 1)
    for k in range(4):                                            # sailing ships
        sx = (now * (9 + k * 3) + k * 260) % 1100 - 70
        sy = 105 + k * 130 + math.sin(now * 0.8 + k) * 4
        pygame.draw.polygon(canvas, (96, 66, 40), [(int(sx) - 9, int(sy)), (int(sx) + 9, int(sy)), (int(sx) + 5, int(sy) + 5), (int(sx) - 5, int(sy) + 5)])
        pygame.draw.line(canvas, (60, 44, 30), (int(sx), int(sy)), (int(sx), int(sy) - 12), 1)
        pygame.draw.polygon(canvas, (240, 234, 216), [(int(sx) + 1, int(sy) - 11), (int(sx) + 8, int(sy) - 3), (int(sx) + 1, int(sy) - 3)])
    draw_topbar()
    draw_text("WORLD ATLAS - SELECT A CONTINENT", 25, 62, COLORS["gold"])
    for i in range(16):
        pts = atlas_blob_pts(i)
        cx, cy = ATLAS_POS[i]
        nm = ATLAS_CONTS[i][0]
        draw_text(nm, cx - len(nm) * 4 + 1, cy - 7, (30, 22, 14), SMALL)
        draw_text(nm, cx - len(nm) * 4, cy - 8, (255, 250, 222), SMALL)
        d = atlas_cont(i)
        tally = {}
        for p, c in d["cells"].items():
            o = atlas_tile_owner(i, p, c)
            tally[o] = tally.get(o, 0) + 1
        dom = max(tally.items(), key=lambda kv: kv[1])[0]
        pygame.draw.circle(canvas, atlas_owner_col(dom), (cx, cy + 14), 5)
        pygame.draw.circle(canvas, (20, 20, 20), (cx, cy + 14), 5, 1)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        buttons["AT_C:%d" % i] = pygame.Rect(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
    draw_text("Tap a continent. Dots show the strongest power there.", 330, 66, (240, 240, 225), TINY)
    button("AT_MAP", "CAMPAIGN MAP", 790, 62, 150, 28, COLORS["panel2"], TINY)

def atlas_blob_pts(i):
    rnd = random.Random(7000 + i)
    col, row = i % 4, i // 4
    cx, cy = 125 + col * 237, 160 + row * 128
    R = 52 + (ATLAS_CONTS[i][3] // 7)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    pts = []
    for k in range(40):
        a = k / 40 * 6.2832
        rr = R * (0.68 + 0.17 * math.sin(a * 2 + ph[0]) + 0.12 * math.sin(a * 3 + ph[1]) + 0.07 * math.sin(a * 5 + ph[2]) + 0.05 * math.sin(a * 9 + ph[3]))
        pts.append((int(cx + math.cos(a) * rr * 1.35), int(cy + math.sin(a) * rr * 0.72)))
    ATLAS_POS[i] = (cx, cy)
    return pts

_atlas_button_old = atlas_button

def atlas_button(key):
    global state, selected_tile
    if state == "ATLAS" and key == "AT_C:0":
        atlas["cont"] = 0
        state = "MAP"
        return True
    return _atlas_button_old(key)

_draw_world_map_mid = draw_world_map

def draw_world_map():
    _draw_world_map_mid()
    if settings["graphics"] == "LOW":
        return
    now = pygame.time.get_ticks() / 1000.0
    vx, vy, vw, vh = MAP_VIEW
    for k in range(6):                                            # birds over the realm
        bx = vx + (now * (18 + k * 4) + k * 140) % (vw + 60) - 30
        by = vy + 40 + (k * 57) % (vh - 80) + math.sin(now + k) * 8
        wing = math.sin(now * 9 + k) * 3
        pygame.draw.line(canvas, (30, 30, 34), (int(bx) - 4, int(by - wing)), (int(bx), int(by)), 1)
        pygame.draw.line(canvas, (30, 30, 34), (int(bx), int(by)), (int(bx) + 4, int(by - wing)), 1)

# -------------------- 0.7.2: THE KINGDOM SITS IN A FOREST ---------------------
_kbg = {}

def kingdom_bg():
    s = _kbg.get("s")
    if s is not None:
        return s
    rnd = random.Random(2024)
    s = pygame.Surface((960, 600))
    s.fill((42, 80, 46))
    for _ in range(140):
        pygame.draw.ellipse(s, rnd.choice(((38, 74, 42), (48, 88, 50), (44, 84, 40), (52, 92, 54))),
                            (rnd.randint(-30, 940), rnd.randint(40, 600), rnd.randint(40, 130), rnd.randint(20, 60)))
    for _ in range(900):
        x, y = rnd.randint(0, 959), rnd.randint(40, 599)
        pygame.draw.line(s, rnd.choice(((30, 62, 36), (60, 104, 60), (70, 112, 58))), (x, y), (x + rnd.randint(-2, 2), y - rnd.randint(3, 6)), 1)
    for _ in range(80):
        x, y = rnd.randint(0, 959), rnd.randint(60, 599)
        pygame.draw.circle(s, rnd.choice(((224, 200, 96), (230, 230, 236), (210, 110, 140), (196, 90, 70))), (x, y), rnd.randint(1, 2))
    for _ in range(40):
        x, y = rnd.randint(0, 959), rnd.randint(60, 599)
        pygame.draw.circle(s, (92, 72, 44), (x, y), rnd.randint(2, 5))
    gx0, gy0 = TILE_GX - 4, TILE_GY - 4
    gx1, gy1 = TILE_GX + (SET_W - 1) * TILE_PX + TILE_W + 4, TILE_GY + (SET_H - 1) * TILE_PY + TILE_H + 4
    pygame.draw.rect(s, (72, 110, 62), (gx0 - 8, gy0 - 8, gx1 - gx0 + 16, gy1 - gy0 + 16), border_radius=18)   # the clearing
    pygame.draw.rect(s, (58, 96, 54), (gx0 - 4, gy0 - 4, gx1 - gx0 + 8, gy1 - gy0 + 8), border_radius=12)
    trees = []
    for k in range(430):
        x, y = rnd.randint(-10, 970), rnd.randint(50, 640)
        if gx0 - 6 < x < gx1 + 6 and gy0 - 6 < y - 14 < gy1 - 14:
            continue                                                  # keep the clearing open
        trees.append((y, x))
    trees.sort()
    for y, x in trees:
        h = rnd.randint(18, 32)
        pygame.draw.ellipse(s, (30, 56, 32), (x - h // 2, y - 2, h, max(4, h // 4)))
        pygame.draw.rect(s, (84, 60, 38), (x - 2, y - h // 3, 4, h // 3))
        c = rnd.choice(((30, 84, 44), (36, 96, 50), (26, 74, 40), (44, 100, 56)))
        pygame.draw.polygon(s, c, [(x - h // 2, y - h // 3), (x, y - h - h // 3), (x + h // 2, y - h // 3)])
        pygame.draw.polygon(s, _lt(c, 1.2), [(x - h // 3, y - h // 2), (x, y - h - h // 3), (x + h // 3, y - h // 2)])
        pygame.draw.polygon(s, _lt(c, 0.85), [(x - h // 2 + 3, y - h // 3 - h // 4), (x, y - h - h // 6), (x + h // 2 - 3, y - h // 3 - h // 4)])
    _kbg["s"] = s
    return s

def kingdom_life():
    t = pygame.time.get_ticks() / 1000.0
    for k in range(4):
        bx = (t * (16 + k * 4) + k * 260) % 1040 - 40
        by = 70 + k * 18 + math.sin(t + k) * 8
        w = math.sin(t * 9 + k) * 3
        pygame.draw.line(canvas, (24, 28, 24), (int(bx) - 4, int(by - w)), (int(bx), int(by)), 1)
        pygame.draw.line(canvas, (24, 28, 24), (int(bx), int(by)), (int(bx) + 4, int(by - w)), 1)
    for k in range(10):                                              # fireflies and drifting leaves
        fx = (k * 97 + t * 14) % 960
        fy = 60 + (k * 61 + math.sin(t * 0.8 + k) * 24 + t * 5) % 540
        c = (236, 226, 120) if k % 2 else (150, 190, 90)
        pygame.draw.circle(canvas, c, (int(fx), int(fy)), 1 + (k % 2))

def kingdom_ground():
    if settings["graphics"] == "LOW":
        canvas.fill(COLORS["grass"])
    else:
        canvas.blit(kingdom_bg(), (0, 0))

# -------------------- 0.7.2: small systems ------------------------------------
for _k in ("Workshop", "Blacksmith", "Bloomery", "Bronze Foundry", "Pattern Forge", "Finery Forge", "Blast Furnace"):
    if _k in BUILDINGS:
        BUILDINGS[_k]["max"] = 8

UNIT_STATS["Bodyguard"] = {"hp": 170, "dmg": 15, "range": 16, "speed": 58, "cd": 0.85, "r": 7}
UNIT_STATS["Medic"] = {"hp": 75, "dmg": 3, "range": 12, "speed": 62, "cd": 1.2, "r": 6}

def survive_rear(u, b, dt, foes, d):
    # Survival tactics: a badly hurt soldier steps back behind the line but keeps fighting from there.
    rear = getattr(u, "rear", None)
    if rear is None:
        rear = u.rear = (clamp(u.x - d * 80.0, 30.0, WORLD_W - 30.0), u.y)
    if math.hypot(u.x - rear[0], u.y - rear[1]) > 8.0:
        move_to(u, rear[0], rear[1], u.speed * 1.1, dt)
        u.face = d
        u.moving = True
        return True
    u.moving = False
    u.timer -= dt
    best, bd = None, (u.range + 14.0) ** 2
    for f in foes:
        d2 = (f.x - u.x) ** 2 + (f.y - u.y) ** 2
        if d2 < bd:
            best, bd = f, d2
    if best is not None:
        dist = math.sqrt(bd) or 1.0
        u.face = 1 if best.x > u.x else -1
        if u.timer <= 0:
            u.timer = u.cd * 1.15
            u.swing = 0.2
            u.swing_dir = ((best.x - u.x) / dist, (best.y - u.y) / dist)
            hit(best, u.dmg * 0.7, u, b, False, False)
    return True

def spawn_role_units(b, side="player"):
    if side != "player":
        return
    n_all = sum(1 for u in b["units"] if u.side == side and not u.support)
    if n_all <= 0:
        return
    cmd = b["cmd"][side]["Commander"]
    d = 1
    add = []
    if has_doc("guard"):
        for i in range(min(8, 4 + n_all // 60)):
            kit = {"armor": (5, 2), "helm": (4, 2), "shield": (3, 2), "weapon": (4, 2)}
            u = Soldier(side, "Bodyguard", cmd.home[0] - 14, cmd.home[1] + (i - 3.5) * 14, 1.5, 1.2, 1, 6, kit, True)
            u.role = "bg"
            add.append(u)
    if has_doc("medic"):
        for i in range(min(6, 1 + n_all // 35)):
            kit = {"armor": (1, 1), "helm": (0, 1), "shield": (0, 1), "weapon": (0, 1)}
            u = Soldier(side, "Medic", cmd.home[0] - 40, cmd.home[1] + (i - 2.5) * 14, 1.0, 1.0, 1, 3, kit, True)
            u.role = "medic"
            add.append(u)
    for u in add:
        u.uid = len(b["units"])
        u.look = make_look() if "make_look" in globals() else None
        b["units"].append(u)

_update_support_old = update_support

def update_support(u, b, dt, foes, t):
    role = getattr(u, "role", None)
    if not role:
        return _update_support_old(u, b, dt, foes, t)
    d = 1 if u.side == "player" else -1
    u.swing = max(0.0, u.swing - dt)
    u.hurt = max(0.0, u.hurt - dt)
    u.timer -= dt
    cm = b["cmd"][u.side]["Commander"]
    if role == "bg":
        cx, cy = (cm.x, cm.y) if cm.alive else (u.x, u.y)
        u.retarget -= dt
        if u.retarget <= 0:
            u.retarget = 0.3
            best, bd = None, (85.0 if cm.alive else 220.0) ** 2
            for f in foes:
                if f.state == "rout":
                    continue
                d2 = (f.x - cx) ** 2 + (f.y - cy) ** 2
                if d2 < bd:
                    best, bd = f, d2
            u.target = best
        tg = u.target
        if tg is not None and tg.alive:
            dist = math.hypot(tg.x - u.x, tg.y - u.y) or 1.0
            u.face = 1 if tg.x > u.x else -1
            if dist <= u.range + 5:
                if u.timer <= 0:
                    u.timer = u.cd
                    u.swing = 0.2
                    u.swing_dir = ((tg.x - u.x) / dist, (tg.y - u.y) / dist)
                    hit(tg, u.dmg, u, b)
            else:
                move_to(u, tg.x, tg.y, u.speed, dt)
            u.moving = True
        else:
            slot = ((u.uid % 8) - 3.5) * 14.0
            move_to(u, cx - d * 16.0, cy + slot, u.speed * 0.8, dt)
            u.moving = False
        return
    # field medic
    u.retarget -= dt
    if u.retarget <= 0:
        u.retarget = 0.5
        best, bs = None, 1e18
        for v in b["units"]:
            if v.side != u.side or not v.alive or v.state == "rout" or v is u:
                continue
            if v.kind in ("Bearer", "Musician") or v.hp >= 0.85 * v.maxhp:
                continue
            sc = (v.x - u.x) ** 2 + (v.y - u.y) ** 2 + (v.hp / v.maxhp) * 9000.0
            if getattr(v, "pulled", False):
                sc *= 0.4
            if sc < bs:
                best, bs = v, sc
        u.target = best
        near, nd = None, 45.0 * 45.0
        for f in foes:
            d2 = (f.x - u.x) ** 2 + (f.y - u.y) ** 2
            if d2 < nd:
                near, nd = f, d2
        u.threat = near
    thr = getattr(u, "threat", None)
    if thr is not None and thr.alive:
        dist = math.hypot(thr.x - u.x, thr.y - u.y) or 1.0
        move_to(u, u.x - (thr.x - u.x) / dist * 40, u.y - (thr.y - u.y) / dist * 40, u.speed * 1.15, dt)
        u.moving = True
        return
    tg = u.target
    u.treat = None
    if tg is not None and tg.alive and tg.hp < tg.maxhp:
        dist = math.hypot(tg.x - u.x, tg.y - u.y)
        if dist > 14.0:
            move_to(u, tg.x - d * 6, tg.y, u.speed, dt)
            u.moving = True
        else:
            u.moving = False
            u.treat = tg
            u.face = 1 if tg.x > u.x else -1
            tg.hp = min(tg.maxhp, tg.hp + 15.0 * dt)
            u.swing = 0.1
    else:
        own = [v for v in b["units"] if v.side == u.side and v.alive and not v.support and v.state != "rout"]
        if own:
            fx = sum(v.x for v in own) / len(own)
            fy = sum(v.y for v in own) / len(own)
            move_to(u, fx - d * 70.0, fy + ((u.uid % 5) - 2) * 18.0, u.speed * 0.6, dt)
        u.moving = False

# -------------------- 0.7.2: MORE REALISTIC SOUND ----------------------------
def _lp_state(a):
    st = [0.0]
    def lp(x):
        st[0] += a * (x - st[0])
        return st[0]
    return lp

def _bp_noise(a_lo, a_hi):
    lo, hi = _lp_state(a_lo), _lp_state(a_hi)
    return lambda x: hi(x) - lo(x)

def build_sounds3():
    snd = audio["sounds"]
    var = audio.setdefault("var", {})
    e = math.exp
    rnd = random.Random(77)

    q = audio.setdefault("q", [])

    def add_var(name, maker, dur, vol, n=3):
        def job():
            lst = []
            for i in range(n):
                lst.append(_make_sound(maker(i), dur, vol))
            var[name] = lst
            snd[name] = lst[0]
        q.append(job)

    def flesh(wp):
        def mk(i):
            f = (78 + 14 * i) * wp
            lp = _lp_state(0.18 + 0.05 * i)
            lp2 = _lp_state(0.5)
            return lambda t: (_sine(f * (1.0 - 0.25 * min(1.0, t * 8)), t) * 0.8 * e(-t * 20)
                              + lp(_noise()) * 1.3 * e(-t * 26) + lp2(_noise()) * 0.35 * e(-t * 70)
                              + (_sine(540 + 60 * i, t) * 0.18 * e(-t * 90)))
        return mk
    def wood(wp):
        def mk(i):
            lp = _lp_state(0.35)
            return lambda t: (lp(_noise()) * 0.9 * e(-t * 55) + _sine((190 + 25 * i) * wp, t) * 0.7 * e(-t * 30)
                              + _sine(430 * wp, t) * 0.3 * e(-t * 45))
        return mk
    def mail(wp):
        def mk(i):
            bp = _bp_noise(0.12, 0.7)
            r = 1.0 + 0.07 * i
            return lambda t: (bp(_noise()) * 1.4 * e(-t * 16)
                              + (_sine(1180 * r, t) + 0.6 * _sine(2190 * r, t) + 0.4 * _sine(3340 * r, t)) * 0.22 * e(-t * 20)
                              + _sine(160, t) * 0.4 * e(-t * 30))
        return mk
    def plate(wp):
        def mk(i):
            r = (1.0 + 0.05 * i) * wp
            return lambda t: ((_sine(820 * r, t) + 0.8 * _sine(820 * r * 2.76, t) + 0.6 * _sine(820 * r * 5.4, t)
                               + 0.4 * _sine(820 * r * 8.93, t)) * 0.3 * e(-t * 7.5)
                              + _noise() * 0.5 * e(-t * 70) + _sine(120, t) * 0.3 * e(-t * 35))
        return mk
    for weapon, wp in (("blade", 1.0), ("spear", 0.85), ("arrow", 1.25)):
        sc = 0.6 if weapon == "arrow" else 1.0
        add_var(weapon + "_flesh", flesh(wp), 0.2 * sc + 0.05, 0.8)
        add_var(weapon + "_wood", wood(wp), 0.16, 0.8)
        add_var(weapon + "_mail", mail(wp), 0.26 * sc + 0.05, 0.7)
        add_var(weapon + "_plate", plate(wp), 0.55 * sc + 0.1, 0.65)
    def arrow_whoosh(i):
        bp = _bp_noise(0.04, 0.35 + 0.05 * i)
        return lambda t: bp(_noise()) * math.sin(3.14159 * min(1.0, t / 0.22)) * 1.6 + _sine(330 - 500 * t, t) * 0.25 * e(-t * 30)
    add_var("whoosh", arrow_whoosh, 0.24, 0.55)
    def volley(i):
        bp = _bp_noise(0.02, 0.3)
        return lambda t: bp(_noise()) * 1.8 * min(1.0, t * 12) * e(-t * 3.2) + _sine(52 + 4 * i, t) * 0.3 * e(-t * 5)
    add_var("volley", volley, 0.7, 0.7, 2)
    def grunt(i):
        lp = _lp_state(0.25)
        f0 = 105 + 22 * i
        return lambda t: (lp(_saw(f0 * (1.0 - 0.35 * t) * (1 + 0.02 * _sine(7, t)), t)) * 1.5 + lp(_noise()) * 0.3) * math.sin(3.14159 * min(1.0, t / 0.28)) ** 0.6
    add_var("grunt", grunt, 0.3, 0.5, 4)
    def roar(i):
        b1, b2, b3 = _bp_noise(0.02, 0.07), _bp_noise(0.07, 0.16), _bp_noise(0.16, 0.3)
        return lambda t: (b1(_noise()) * 1.6 + b2(_noise()) * 1.2 + b3(_noise()) * 0.6) * (0.25 + 0.75 * math.sin(3.14159 * min(1.0, t / 1.3)) ** 1.5) * (0.8 + 0.2 * _sine(5.5, t))
    add_var("roar", roar, 1.3, 0.7, 1)
    def hoof(i):
        lp = _lp_state(0.22)
        pat = (0.0, 0.09, 0.2, 0.31, 0.4, 0.51, 0.62, 0.71)
        def fn(t):
            v = 0.0
            for k, t0 in enumerate(pat):
                if t >= t0:
                    x = t - t0
                    v += (_sine(70 + 12 * (k % 2), x) * e(-x * 26) + lp(_noise()) * 0.8 * e(-x * 60)
                          + _noise() * 0.15 * e(-x * 200)) * (0.9 if k % 2 else 1.0)
            return v
        return fn
    add_var("gallop", hoof, 0.9, 0.55, 2)
    def brass(f0, f1, dur):
        lp = _lp_state(0.3)
        def fn(t):
            f = f0 + (f1 - f0) * min(1.0, t / max(0.01, dur - 0.25))
            env = min(1.0, t / 0.07) * min(1.0, max(0.0, (dur - t) / 0.25))
            vib = 1.0 + 0.006 * _sine(5.5, t) * min(1.0, t * 2)
            w = 0.0
            for k in range(1, 7):
                w += _sine(f * k * vib, t) / (k ** 1.15)
            return (w * 0.55 + lp(_noise()) * 0.12 * env) * env
        return fn, dur
    for name, (a, b2, d) in (("m_CHARGE", (196, 392, 1.1)), ("m_RETREAT", (392, 196, 1.2))):
        fn, dur = brass(a, b2, d)
        q.append(lambda name=name, fn=fn, dur=dur: snd.__setitem__(name, _make_sound(fn, dur, 0.5)))
    def march(i):
        lp = _lp_state(0.2)
        return lambda t: lp(_noise()) * 0.9 * e(-t * 30) + _sine(60, t) * 0.3 * e(-t * 25)
    add_var("step", march, 0.12, 0.35, 3)
    q.append(lambda: snd.__setitem__("unsheath", _make_sound(lambda t: _bp_noise(0.05, 0.6)(_noise()) * 0.9 * min(1.0, t * 10) * e(-t * 5) + _sine(2600 + 2000 * t, t) * 0.12 * e(-t * 5), 0.45, 0.5)))
    def heal(t):
        return (_sine(880, t) * e(-t * 6) + (_sine(1320, t) * e(-(t - 0.1) * 6) if t > 0.1 else 0.0)) * 0.35
    q.append(lambda: snd.__setitem__("heal", _make_sound(heal, 0.5, 0.4)))
    q.append(lambda: snd.__setitem__("bird", _make_sound(lambda t: _sine(2400 + 900 * math.sin(t * 30) * (1 + t * 3), t) * math.sin(3.14159 * min(1.0, t / 0.18)) * 0.3, 0.18, 0.3)))

def audio_tick():
    # Builds one queued sound per call so the game never freezes while the new sounds are made.
    q = audio.get("q")
    if q and audio.get("ok"):
        try:
            q.pop(0)()
        except Exception:
            pass

_init_audio_old = init_audio

def init_audio():
    first = not audio["ready"]
    _init_audio_old()
    if first and audio["ok"]:
        try:
            build_sounds3()
        except Exception:
            pass

_play_sound_old = play_sound

def play_sound(name, vol=1.0):
    v = audio.get("var", {}).get(name)
    if v:
        s = random.choice(v)
        if not (settings["sound"] and audio["ok"]) or mute_sim:
            return
        try:
            s.set_volume(clamp(vol * settings.get("sfx_vol", 100) / 100.0, 0.0, 1.0))
            s.play()
        except Exception:
            pass
        return
    return _play_sound_old(name, vol)

# ---- SKIP no longer freezes: the rest of the battle is simulated a slice per frame ----
_update_battle_old = update_battle

def update_battle(dt):
    global mute_sim
    b = battle
    if b is not None and b.get("skipping") and b["result"] is None:
        t0 = time.perf_counter()
        mute_sim = True
        try:
            while time.perf_counter() - t0 < 0.07:
                if (b["over"] and b["end_timer"] <= 0) or b["skip_steps"] >= 14000:
                    break
                battle_step(b, SIM_DT * 1.5)
                b["skip_steps"] += 1
        finally:
            mute_sim = False
        del b["sfx"][:]
        if (b["over"] and b["end_timer"] <= 0) or b["skip_steps"] >= 14000:
            b["skipping"] = False
            finalize_battle(b)
        return
    return _update_battle_old(dt)

_draw_battle_old = draw_battle

def draw_battle():
    _draw_battle_old()
    b = battle
    if b is not None and b.get("skipping"):
        pygame.draw.rect(canvas, (20, 24, 30), (330, 250, 300, 70), border_radius=10)
        pygame.draw.rect(canvas, COLORS["gold"], (330, 250, 300, 70), 2, border_radius=10)
        dots = "." * (1 + int(pygame.time.get_ticks() / 300) % 3)
        draw_text("SIMULATING THE REST" + dots, 350, 262, COLORS["white"], SMALL)
        pa, pe = active_hp(b, "player"), active_hp(b, "enemy")
        frac = pa / max(1.0, pa + pe)
        pygame.draw.rect(canvas, (150, 60, 60), (350, 292, 260, 12))
        pygame.draw.rect(canvas, (70, 120, 210), (350, 292, int(260 * frac), 12))

# -------------------- DRAW: TREASURY ------------------------

def draw_econ():
    canvas.fill((44, 46, 40))
    draw_topbar()
    # ---- taxes
    panel((14, 62, 300, 526))
    draw_text("TAXES AND REALM", 28, 70, COLORS["gold"], SMALL)
    for i, (name, mult, _) in enumerate(TAX_LEVELS):
        button(f"T_RATE_{i}", name if name != "Crushing" else "Crush", 24 + i * 57, 94, 54, 30,
               COLORS["green"] if tax_rate == i else COLORS["panel2"], TINY)
    per_tick = tax_income()
    draw_text(f"Tax rate: {TAX_LEVELS[tax_rate][0]}  (x{TAX_LEVELS[tax_rate][1]})", 28, 134,
              COLORS["white"], SMALL)
    draw_text(f"Taxes: about {int(per_tick * 12)} gold per minute", 28, 156, COLORS["gold"], TINY)
    cc = class_counts()
    for i, (k, v) in enumerate(cc.items()):
        draw_text(f"{k}: {v}  (x{CLASS_YIELD[k]})", 28, 180 + i * 18, COLORS["white"], TINY)
    draw_text(f"Unrest {int(unrest)}%  -> income x{unrest_mult():.2f}", 28, 262, COLORS["white"], TINY)
    bar = pygame.Rect(28, 282, 262, 14)
    pygame.draw.rect(canvas, (20, 20, 18), bar)
    col = COLORS["green"] if unrest < 40 else COLORS["gold"] if unrest < 70 else COLORS["red"]
    pygame.draw.rect(canvas, col, (bar.x, bar.y, int(bar.w * clamp(unrest, 0, 100) / 100.0), bar.h))
    pygame.draw.rect(canvas, (90, 90, 80), bar, 1)
    draw_text("Barracks, Watchtowers and a Town Hall calm the people.", 28, 302, COLORS["grey"], TINY)
    draw_text("Unrest above 80% can cause riots.", 28, 318, COLORS["grey"], TINY)
    n, rent = rent_per_minute()
    draw_text(f"Territory rent: {n} lands, about {int(rent)} gold per minute", 28, 346,
              COLORS["gold"], TINY)
    draw_text("Rent travels to the capital in convoys.", 28, 362, COLORS["grey"], TINY)
    draw_text(f"Convoys on the road: {len(convoys)}", 28, 382, COLORS["white"], TINY)
    button("ESC_CYCLE", f"ESCORT LEVEL {escort_level}  ({GUARD_COST[escort_level]} gold / convoy)",
           24, 404, 270, 34, COLORS["blue"], TINY)
    draw_text("Escorts cut ambush losses. Markets raise rent.", 28, 444, COLORS["grey"], TINY)
    draw_text(f"Raided lands: {raided_count()} (see World Map)", 28, 462, COLORS["white"], TINY)
    # ---- contracts
    panel((324, 62, 300, 526))
    draw_text("CONTRACTS FOR HIRE", 338, 70, COLORS["gold"], SMALL)
    if not contracts:
        draw_text("No offers right now. Employers come and go.", 338, 100, COLORS["grey"], TINY)
    for i, c in enumerate(contracts[:3]):
        y = 94 + i * 100
        pygame.draw.rect(canvas, COLORS["panel2"], (334, y, 280, 92), border_radius=6)
        ok = qualified(c["kind"], c["rk"]) >= c["n"]
        draw_text(f"{c['type']} - {c['employer']}", 342, y + 5, COLORS["gold"], TINY)
        draw_text(f"{c['n']} {c['kind']} of Rank {c['rk']}+  ({qualified(c['kind'], c['rk'])} ready)",
                  342, y + 23, COLORS["white"] if ok else (230, 110, 90), TINY)
        draw_text(f"{c['secs']}s   pay {c['pay']}g   losses ~{int(c['risk'] * 100)}%",
                  342, y + 40, COLORS["white"], TINY)
        button(f"ACCEPT_{i}", "SEND REGIMENT", 342, y + 58, 150, 28,
               COLORS["green"] if ok else (60, 60, 55), TINY)
    draw_text("ON CONTRACT", 338, 400, COLORS["gold"], SMALL)
    if not away:
        draw_text("No regiments are away.", 338, 424, COLORS["grey"], TINY)
    for i, a in enumerate(away[:4]):
        cnt = sum(k for _, k in a["taken"])
        draw_text(f"{cnt} {a['kind']} - {a['employer'][:16]}  {int(a['left'])}s", 338, 424 + i * 18,
                  COLORS["white"], TINY)
    # ---- market and log
    panel((634, 62, 312, 526))
    draw_text("MARKET", 648, 70, COLORS["gold"], SMALL)
    if price_event:
        draw_text(price_event["text"][:44], 648, 96, (240, 200, 90), TINY)
        draw_text(f"{price_event['kind']} x{price_event['mult']}  ({int(price_event['left'])}s left)",
                  648, 112, (240, 200, 90), TINY)
    else:
        draw_text("Prices are steady. Wars change them.", 648, 96, COLORS["grey"], TINY)
    draw_text(f"Grain sells for {0.8 * price_mult('Grain'):.2f} gold each.", 648, 136, COLORS["white"], TINY)
    button("SELL_FOOD", "SELL 20 FOOD", 648, 156, 150, 32, f=TINY)
    draw_text("RAW MATERIALS (buy 10)", 648, 198, COLORS["gold"], SMALL)
    for i, nm in enumerate(RAW_PRICES):
        button("BUYRAW_" + nm, f"{nm} {RAW_PRICES[nm] * 10}g", 648 + (i % 2) * 154, 220 + (i // 2) * 32, 148, 28,
               COLORS["panel2"], TINY)
    draw_text("Gear exports: Armory > Inventory (SELL),", 648, 354, COLORS["white"], TINY)
    draw_text("or Armory > Quotas (EXPORT) for automatic sales.", 648, 370, COLORS["white"], TINY)
    draw_text("RECENT EVENTS", 648, 396, COLORS["gold"], SMALL)
    for i, line in enumerate(event_log[-4:]):
        for k, part in enumerate(wrap_text(line, 44)[:2]):
            draw_text(part, 648, 420 + i * 36 + k * 15, COLORS["white"], TINY)

def econ_button(key):
    global tax_rate, escort_level, quota_pick, quota_scroll, state
    global quota_dd, quota_dd_slot, quota_dd_page
    if key.startswith("T_RATE_"):
        tax_rate = int(key[7:])
        notify("Tax rate: " + TAX_LEVELS[tax_rate][0])
    elif key == "ESC_CYCLE":
        escort_level = (escort_level + 1) % 4
    elif key.startswith("ACCEPT_"):
        accept_contract(int(key[7:]))
    elif key == "SELL_FOOD":
        sell_food(20)
    elif key.startswith("BUYRAW_"):
        if key[7:] in RAW_PRICES:
            buy_raw(key[7:])
    elif key.startswith("SELL_"):
        name = key[5:]
        gold = sell_item(name, 1)
        notify(f"Exported {name} for {gold} gold.")
    elif key == "RELIEVE":
        start_relief(*selected_tile)
    elif key == "BRIBE":
        bribe_raiders(*selected_tile)
    elif key.startswith("QUP_"):
        quota_targets[key[4:]] = quota_targets.get(key[4:], 0) + 5
    elif key.startswith("QDN_"):
        name = key[4:]
        quota_targets[name] = quota_targets.get(name, 0) - 5
        if quota_targets[name] <= 0:
            del quota_targets[name]
            export_flags.discard(name)
    elif key.startswith("QEXP_"):
        name = key[5:]
        if name in export_flags:
            export_flags.discard(name)
        else:
            export_flags.add(name)
    elif key.startswith("QDEL_"):
        quota_targets.pop(key[5:], None)
        export_flags.discard(key[5:])
    elif key == "QDD_OPEN":
        quota_dd = not quota_dd
        quota_dd_page = 0
    elif key.startswith("QDD_SLOT_"):
        quota_dd_slot = int(key[9:])
        quota_dd_page = 0
    elif key == "QDD_NEXT":
        quota_dd_page += 1
    elif key == "QDD_PREV":
        quota_dd_page = max(0, quota_dd_page - 1)
    elif key.startswith("QDD_LOCK_"):
        nm = key[9:]
        if nm in ITEMS:
            notify(f"{nm} needs metallurgy tier {ITEMS[nm][1]} (RESEARCH).")
    elif key.startswith("QDD_PICK_"):
        name = key[9:]
        if name in ITEMS:
            quota_targets[name] = 10
            quota_dd = False
            notify(f"Quota added: {name} x10 (use +5 / -5 to change it).")
    elif key == "Q_NEXT":
        quota_pick += 1
    elif key == "Q_ADD":
        avail = quota_choices()
        if avail:
            quota_targets[avail[quota_pick % len(avail)]] = 10
            quota_pick = 0
    elif key == "Q_SUP":
        quota_scroll = max(0, quota_scroll - 1)
    elif key == "Q_SDN":
        quota_scroll = min(quota_scroll + 1, max(0, len(quota_targets) - 6))
    elif key == "NAV_ECON":
        state = "ECON"
    else:
        return False
    return True

# -------------------- DRAW: ARMY TAB ------------------------

army_tab = "ROSTER"
army_filter = 0
rank_filter = None
army_scroll = 0
sel_soldier = None
LEGION_NAMES = {"Infantry": "Iron Vanguard", "Spearmen": "Pike Wall",
                "Archers": "Greenfeather Archers", "Cavalry": "Red Lancers"}
FILTERS = ["ALL", "Infantry", "Spearmen", "Archers", "Cavalry", "INJURED"]

def draw_portrait(cx, cy, s, look, kind="Infantry", rank=1, color=None):
    # A little bust of the soldier: scale s is roughly the head radius.
    body = color or COLORS["player"]
    fem = look.get("sex", "M") == "F"
    sc = BUILD_SCALE.get(look.get("build", "average"), 1.0) * (0.92 if fem else 1.0)
    skin = SKIN_TONES[look["skin"]]
    hair = HAIR_TONES[look["hair"]]
    if look["style"] == 4 and fem:                       # a braid hangs behind the shoulder
        for k in range(5):
            pygame.draw.circle(canvas, hair, (cx - int(s * 0.95) - k // 3, cy + int(s * (0.5 + 0.38 * k))),
                               max(1, int(s * 0.2)))
    if fem:                                              # narrow shoulders, flared skirt
        sk = [(cx - int(s * 0.7), cy + int(s * 1.2)), (cx + int(s * 0.7), cy + int(s * 1.2)),
              (cx + int(s * 1.9 * sc), cy + int(s * 3.4)), (cx - int(s * 1.9 * sc), cy + int(s * 3.4))]
        pygame.draw.polygon(canvas, body, sk)
        pygame.draw.polygon(canvas, (30, 28, 24), sk, 1)
        pygame.draw.ellipse(canvas, body, (cx - int(s * 1.0), cy + int(s * 1.0), int(s * 2.0), int(s * 1.6)))
        pygame.draw.line(canvas, shade(body, 0.55), (cx - int(s * 0.75), cy + int(s * 2.0)), (cx + int(s * 0.75), cy + int(s * 2.0)), 2)
    else:                                                # broad shoulders
        pygame.draw.ellipse(canvas, body, (cx - int(s * 2.0 * sc), cy + int(s * 1.1), int(s * 4.0 * sc), int(s * 1.9)))
        pygame.draw.ellipse(canvas, (30, 28, 24), (cx - int(s * 2.0 * sc), cy + int(s * 1.1), int(s * 4.0 * sc), int(s * 1.9)), 1)
        pygame.draw.circle(canvas, body, (cx, cy + int(s * 1.9)), int(s * 1.5 * sc))
    if fem:                                              # a lighter collar marks the tunic's neckline
        pygame.draw.circle(canvas, shade(body, 1.3), (cx, cy + int(s * 1.15)), max(1, int(s * 0.28)))
    pygame.draw.circle(canvas, skin, (cx, cy), int(s))
    if look["style"] in (3, 4) and fem:
        pygame.draw.circle(canvas, hair, (cx, cy - int(s * 0.3)), int(s * 0.95))
        pygame.draw.circle(canvas, skin, (cx, cy + int(s * 0.2)), int(s * 0.78))
        if look["style"] == 3:                            # ponytail swings out behind the head
            pygame.draw.circle(canvas, hair, (cx + int(s * 1.0), cy + int(s * 0.1)), max(2, int(s * 0.32)))
            pygame.draw.line(canvas, hair, (cx + int(s * 0.7), cy - int(s * 0.3)),
                             (cx + int(s * 1.1), cy + int(s * 0.6)), max(1, int(s * 0.25)))
    elif look["style"] == 1:
        pygame.draw.circle(canvas, hair, (cx, cy - int(s * 0.35)), int(s * 0.85))
        pygame.draw.circle(canvas, skin, (cx, cy + int(s * 0.15)), int(s * 0.8))
    elif look["style"] == 2:
        pygame.draw.circle(canvas, hair, (cx, cy - int(s * 0.3)), int(s * 1.02))
        pygame.draw.rect(canvas, hair, (cx - int(s), cy - int(s * 0.3), int(s * 0.35), int(s * 1.4)))
        pygame.draw.rect(canvas, hair, (cx + int(s * 0.65), cy - int(s * 0.3), int(s * 0.35), int(s * 1.4)))
        pygame.draw.circle(canvas, skin, (cx, cy + int(s * 0.2)), int(s * 0.78))
    if look.get("beard") and not fem:
        pygame.draw.circle(canvas, hair, (cx, cy + int(s * 0.7)), int(s * 0.5))
    pygame.draw.circle(canvas, (30, 28, 24), (cx - int(s * 0.35), cy - int(s * 0.1)), max(1, int(s * 0.1)))
    pygame.draw.circle(canvas, (30, 28, 24), (cx + int(s * 0.35), cy - int(s * 0.1)), max(1, int(s * 0.1)))
    if fem and s >= 8:                                    # lashes and lips on larger portraits
        for ex in (-0.35, 0.35):
            pygame.draw.line(canvas, (30, 28, 24), (cx + int(s * (ex - 0.14)), cy - int(s * 0.2)),
                             (cx + int(s * (ex + 0.14)), cy - int(s * 0.2)), 1)
        pygame.draw.circle(canvas, (190, 90, 90), (cx, cy + int(s * 0.45)), max(1, int(s * 0.1)))
    if rank >= 1:
        draw_rank_badge(cx + int(s * 1.25), cy - int(s * 0.7), rank, max(3, int(s * 0.3)))

def filtered_roster():
    f = FILTERS[army_filter]
    rows = [s for s in roster if (f == "ALL" or (f == "INJURED" and s["inj"] >= 1)
            or s["kind"] == f) and (rank_filter is None or s["rank"] == rank_filter)]
    rows.sort(key=lambda s: (-s["rank"], -s["kills"], s["id"]))
    return rows

def bar(x, y, w, frac, color, label=None):
    pygame.draw.rect(canvas, (20, 20, 18), (x, y, w, 8))
    pygame.draw.rect(canvas, color, (x, y, int(w * clamp(frac, 0, 1)), 8))
    pygame.draw.rect(canvas, (90, 90, 80), (x, y, w, 8), 1)
    if label:
        draw_text(label, x + w + 6, y - 3, COLORS["white"], TINY)

def draw_army():
    canvas.fill((44, 46, 40))
    draw_topbar()
    for i, tab in enumerate(["ROSTER", "COMMANDERS", "SECURITY", "GUARDS", "LEGIONS", "QRF", "MERCS"]):
        button("ARMYTAB_" + tab, tab, 14 + i * 110, 58, 106, 32,
               COLORS["green"] if army_tab == tab else COLORS["panel2"], TINY)
    if battle is not None and battle["result"] is None:
        button("NAV_BATTLE", "WATCH BATTLE", 796, 58, 150, 32, COLORS["red"], TINY)
    elif battle is not None:
        button("NAV_BATTLE", "BATTLE RESULT", 796, 58, 150, 32, COLORS["gold"], TINY)
    draw_text(f"Soldiers {army_total()} (reserve {reserve_count()})   Civilians {civilians()}   Wounded {injured_count(30)}",
              14, 94, COLORS["white"], TINY)
    if army_tab == "ROSTER":
        draw_roster_tab()
    elif army_tab == "COMMANDERS":
        draw_commanders_tab()
    elif army_tab == "SECURITY":
        draw_security_tab()
    elif army_tab == "GUARDS":
        draw_guards_tab()
    elif army_tab == "QRF":
        draw_qrf_tab()
    elif army_tab == "MERCS":
        draw_mercs_tab()
    else:
        draw_legions_tab()

def draw_roster_tab():
    global sel_soldier
    panel((14, 110, 570, 478))
    button("ARMY_FILTER", "SHOW: " + FILTERS[army_filter], 24, 116, 190, 28, COLORS["blue"], TINY)
    rows = filtered_roster()
    draw_text(f"{len(rows)} soldiers" + (f" (Rank {rank_filter})" if rank_filter is not None else ""), 230, 122, COLORS["grey"], TINY)
    button("ARMY_UP", "UP", 470, 116, 50, 28, f=TINY)
    button("ARMY_DN", "DN", 526, 116, 50, 28, f=TINY)
    # every rank 0-8 is always listed, even with nobody in it; tap one to filter
    for rk in range(9):
        cx0 = 22 + rk * 62
        n_r = sum(ranks[k][rk] for k in army)
        on = rank_filter == rk
        cell = pygame.Rect(cx0, 148, 58, 40)
        pygame.draw.rect(canvas, COLORS["green"] if on else COLORS["panel2"], cell, border_radius=4)
        draw_rank_badge(cx0 + 10, 158, rk, 4)
        draw_text(f"R{rk}", cx0 + 22, 150, COLORS["gold"], TINY)
        draw_text(RANK_SHORT[rk][:7], cx0 + 3, 164, COLORS["grey"], TINY)
        draw_text(str(n_r), cx0 + 36, 150, COLORS["white"] if n_r else (110, 110, 100), TINY)
        buttons["RANKF_" + str(rk)] = cell
    for i, s in enumerate(rows[army_scroll:army_scroll + 9]):
        y = 194 + i * 43
        r = pygame.Rect(22, y, 554, 40)
        pygame.draw.rect(canvas, COLORS["green"] if sel_soldier == s["id"] else COLORS["panel2"],
                         r, border_radius=5)
        draw_portrait(44, y + 14, 9, s["look"], s["kind"], s["rank"])
        draw_text(s["name"], 66, y + 3, COLORS["white"], SMALL)
        draw_text(f"{s['kind']}  R{s['rank']} {RANK_SHORT[s['rank']]}", 66, y + 22, COLORS["grey"], TINY)
        sk, di = eff_skill(s), eff_disc(s)
        draw_text(f"Skill {sk}  Disc {di}", 310, y + 4, COLORS["gold"], TINY)
        draw_text(f"{s['kills']} kills  " + duty_label(s["duty"]), 310, y + 22, COLORS["white"], TINY)
        col = COLORS["green"] if s["inj"] < 30 else COLORS["gold"] if s["inj"] < 70 else COLORS["red"]
        bar(420, y + 8, 100, s["inj"] / 100.0, col)
        draw_text(inj_status(s["inj"]), 428, y + 22, COLORS["white"], TINY)
        buttons["SOL_" + str(s["id"])] = r
    panel((594, 110, 352, 478))
    s = by_id(sel_soldier) if sel_soldier else None
    if s is None and rows:
        s = rows[0]
        sel_soldier = s["id"]
    if s is None:
        draw_text("No soldiers match.", 612, 130, COLORS["grey"], SMALL)
        return
    draw_portrait(690, 175, 34, s["look"], s["kind"], s["rank"])
    draw_text(s["name"], 748, 140, COLORS["gold"], FONT)
    draw_text(f"{s['kind']}  -  " + duty_label(s["duty"]), 748, 168, COLORS["white"], SMALL)
    draw_rank_badge(900, 150, s["rank"], 7)
    draw_text(f"Rank {s['rank']}: {RANKS[s['rank']][0]}", 612, 262, COLORS["white"], TINY)
    sk, di = eff_skill(s), eff_disc(s)
    draw_text("Skill", 612, 288, COLORS["white"], SMALL)
    bar(690, 292, 170, sk / 10.0, COLORS["gold"], f"{sk}/10  +{int(skill_progress(s) * 100)}%")
    draw_text("Discipline", 612, 312, COLORS["white"], SMALL)
    bar(690, 316, 170, di / 10.0, COLORS["blue"], f"{di}/10  +{int(disc_progress(s) * 100)}%")
    draw_text("Condition", 612, 336, COLORS["white"], SMALL)
    bar(690, 340, 170, 1.0 - s["inj"] / 100.0,
        COLORS["green"] if s["inj"] < 30 else COLORS["gold"] if s["inj"] < 70 else COLORS["red"],
        inj_status(s["inj"]))
    lines = [f"Crit chance  {int(SKILL_CRIT[sk - 1] * 100)}%",
             f"Parry chance  {int(SKILL_PARRY[sk - 1] * 100)}%",
             f"Hit vs equal foe  80%  (+5% per skill level)",
             f"Damage  x{0.75 + 0.05 * sk:.2f}",
             f"Rout point  {('never' if DISC_BREAK[di - 1] is None else str(int(DISC_BREAK[di - 1] * 100)) + '% dead')}",
             f"Order delay  {DISC_DELAY[di - 1]:.1f}s",
             f"Kills {s['kills']}   Battles {s['battles']}"]
    for i, line in enumerate(lines):
        draw_text(line, 612, 372 + i * 20, COLORS["white"], TINY)
    draw_text("Ability: " + SKILL_ABILITIES[sk - 1][0], 612, 516, COLORS["gold"], TINY)
    draw_text(SKILL_ABILITIES[sk - 1][1][:58], 612, 532, COLORS["white"], TINY)
    if sk < 10:
        draw_text(f"Next (Skill {sk + 1}): " + SKILL_ABILITIES[sk][0] + (" - battles only" if sk + 1 > YARD_SKILL_CAP else ""),
                  612, 548, COLORS["grey"], TINY)
    if s["inj"] >= 70:
        draw_text("Bedridden: will not fight until healed.", 612, 566, (230, 110, 90), TINY)
    elif s["inj"] >= 30:
        draw_text("Wounded: weaker, slower and less tough.", 612, 566, COLORS["gold"], TINY)
    else:
        draw_text("Drill to Skill 6 / Discipline 5; battle teaches the rest.", 612, 566, COLORS["grey"], TINY)

def draw_commanders_tab():
    panel((14, 110, 466, 478))
    T = player_tactics()
    draw_portrait(70, 160, 30, cmd_look(), "Commander", 8, cmd_color())
    button("CE_OPEN", "CUSTOMISE", 360, 124, 106, 30, COLORS["panel2"], TINY)
    draw_text(commander["name"], 130, 128, COLORS["gold"], FONT)
    draw_text(f"Level {commander['level']}  -  {tactics_label(T)} tactics", 130, 158, COLORS["white"], SMALL)
    bar(130, 186, 220, commander["xp"] / float(3 * commander["level"]), COLORS["gold"],
        f"XP {commander['xp']}/{3 * commander['level']}")
    draw_text("The commander picks the battle plan and gives every order.", 28, 230, COLORS["white"], TINY)
    draw_text(f"Thinks every {max(1.0, 7.5 - 0.65 * T):.1f}s.   Mistake chance "
              f"{int(clamp(0.6 - 0.055 * T, 0.03, 0.6) * 100)}%.", 28, 250, COLORS["white"], TINY)
    draw_text("Orders known:", 28, 280, COLORS["gold"], SMALL)
    for i, o in enumerate(repertoire(T)):
        draw_text(o.title(), 40 + (i % 3) * 140, 306 + (i // 3) * 22, ORDER_COLORS[o], TINY)
    st = commander.get("style", "Counter-Puncher")
    draw_text("Style: " + st, 28, 346, COLORS["gold"], SMALL)
    for i, line in enumerate(wrap_text(STYLES[st]["info"], 52)[:2]):
        draw_text(line, 28, 368 + i * 16, COLORS["white"], TINY)
    for i, line in enumerate(wrap_text("Favours: " + ", ".join(STYLES[st]["tactics"]), 56)[:3]):
        draw_text(line, 28, 404 + i * 15, COLORS["grey"], TINY)
    draw_text("RIVAL KINGDOMS", 28, 450, COLORS["gold"], SMALL)
    for i, (house, col) in enumerate(HOUSES.items()):
        tiles = [territories[y][x] for (x, y) in kingdom_tiles() if territories[y][x].get("house") == house]
        pygame.draw.rect(canvas, col, (28, 478 + i * 20, 12, 12))
        draw_text(f"{house}: {len(tiles)} lands, strength {sum(t['strength'] for t in tiles)}",
                  48, 476 + i * 20, COLORS["white"], TINY)
    inv = [t for row in territories for t in row if t.get("invade") and t["raid"] > 0]
    for i, t in enumerate(inv[:2]):
        draw_text(f"INVASION: {t['raid_house']} -> {t['name']}  {int(t['raid'])}s", 28, 548 + i * 16,
                  (230, 110, 90), TINY)
    panel((490, 110, 456, 478))
    draw_text("HIRED COMMANDERS (" + str(len(hired)) + "/4)", 504, 118, COLORS["gold"], SMALL)
    used = {L["cmd"]: L["name"] for L in legions}
    for i, c in enumerate(hired[:4]):
        y = 144 + i * 44
        pygame.draw.rect(canvas, COLORS["panel2"], (500, y, 436, 40), border_radius=5)
        draw_portrait(522, y + 12, 8, c["look"], "Commander", 8)
        draw_text(f"{c['name']}  L{c['level']}", 544, y + 2, COLORS["white"], TINY)
        draw_text(f"{c['style'][:16]}  loyalty {int(c['loyalty'])}  " + (used.get(c["id"]) or "free"),
                  544, y + 20, COLORS["grey"], TINY)
        button("CMD_DISMISS_" + str(c["id"]), "DISMISS", 850, y + 6, 80, 28, (110, 60, 50), TINY)
    draw_text("CANDIDATES FOR HIRE", 504, 330, COLORS["gold"], SMALL)
    for i, c in enumerate(candidates[:3]):
        y = 356 + i * 52
        pygame.draw.rect(canvas, COLORS["panel2"], (500, y, 436, 48), border_radius=5)
        draw_portrait(522, y + 14, 9, c["look"], "Commander", 8)
        draw_text(f"{c['name']}  L{c['level']}", 544, y + 3, COLORS["white"], TINY)
        draw_text(f"{c['style'][:18]} / {c['trait']}  loy {int(c['loyalty'])}  {c['cost']}g", 544, y + 24,
                  COLORS["gold"], TINY)
        button("CMD_HIRE_" + str(i), "HIRE", 850, y + 9, 80, 30, COLORS["green"], TINY)
    draw_text("Hired commanders lead legions. Better = better tactics,", 504, 520, COLORS["grey"], TINY)
    draw_text("but low loyalty may ignore orders. New faces arrive yearly.", 504, 538, COLORS["grey"], TINY)

terr_scroll = 0

def duty_label(d):
    if d == "reserve":
        return "Reserve"
    kind, _, rest = d.partition(":")
    if kind == "sec":
        return "Security"
    if kind == "grd":
        return "Guard"
    if kind == "qrf":
        return "QRF"
    L = legion_by_id(int(rest)) if rest.isdigit() else None
    return "Legion" if L is None else L["name"][:14]

def owned_tiles(include_capital):
    out = []
    for y in range(MAP_H):
        for x in range(MAP_W):
            t = territories[y][x]
            if t["owner"] == 1 and (include_capital or (x, y) != CAPITAL):
                out.append((x, y))
    return out

cv_scroll = 0

def draw_security_tab():
    panel((14, 110, 400, 478))
    draw_text("REALM SECURITY", 28, 118, COLORS["gold"], SMALL)
    rows = [("Watchtowers", blevels["Watchtower"]), ("Walls", blevels["Walls"]),
            ("Gatehouses", blevels["Gatehouse"]), ("Barracks", blevels["Barracks"])]
    for i, (k, v) in enumerate(rows):
        draw_text(f"{k}: level total {v}", 28, 146 + i * 20, COLORS["white"], TINY)
    draw_text(f"Ambush risk x{defence_mult():.2f}   Auto-legion cover x{legion_cover():.2f}", 28, 234,
              COLORS["white"], TINY)
    draw_text(f"Defence vs invasion: {int(defence_strength())}   Unrest {int(unrest)}%", 28, 252,
              COLORS["white"], TINY)
    button("ESC_CYCLE", f"HIRED ESCORT LEVEL {escort_level}  ({GUARD_COST[escort_level]}g)",
           28, 276, 360, 32, COLORS["blue"], TINY)
    button("ESC_SIZE", f"SQUAD PER CONVOY: {escort_size} soldiers" if escort_size else "SQUAD PER CONVOY: none",
           28, 314, 360, 32, COLORS["green"], TINY)
    for i, line in enumerate(wrap_text("Every convoy gets its OWN squad when it leaves (fast riders and Rank 2-3 "
            "first). If bandits ambush it, the squad fights in a ring around the cart; with 3+ "
            "fit members you can watch the fight. The squad returns to reserve when the convoy "
            "arrives. At least 5 soldiers always stay home.", 46)):
        draw_text(line, 28, 356 + i * 17, COLORS["grey"], TINY)
    draw_text(f"Reserve available: {reserve_count()}   On convoys: "
              f"{sum(1 for s in roster if s['duty'].startswith('esc'))}", 28, 470, COLORS["gold"], SMALL)
    draw_swatches("sec", 28, 548, team_colors["sec"], "SECURITY SHIRT COLOUR")
    panel((424, 110, 522, 478))
    draw_text("CONVOYS ON THE ROAD", 436, 118, COLORS["gold"], SMALL)
    button("TERR_UP", "UP", 840, 114, 44, 26, f=TINY)
    button("TERR_DN", "DN", 890, 114, 44, 26, f=TINY)
    if not convoys:
        for i, line in enumerate(wrap_text("No convoys are travelling. Territories send one when their stock "
                "is big enough; each gets a squad of the size set on the left.", 52)):
            draw_text(line, 436, 150 + i * 17, COLORS["grey"], TINY)
    for i, cv in enumerate(convoys[terr_scroll:terr_scroll + 10]):
        yy = 146 + i * 43
        pygame.draw.rect(canvas, COLORS["panel2"], (432, yy, 506, 40), border_radius=5)
        n = duty_count(esc_duty(cv))
        draw_text(cv_label(cv), 442, yy + 4, COLORS["white"], TINY)
        draw_text(f"at {cv_pos_name(cv)}   cargo {int(sum(cv['cargo'].values()))}", 442, yy + 22,
                  COLORS["grey"], TINY)
        draw_text(f"Squad {n}", 640, yy + 4, COLORS["gold"] if n else COLORS["grey"], TINY)
        draw_text("held in ambush" if cv.get("hold") else ("guarded" if n >= 3 else "light guard" if n else "unguarded"),
                  640, yy + 22, COLORS["grey"], TINY)
        button(f"CVSQ_DN_{cv['id']}", "-5", 740, yy + 5, 90, 30, f=TINY)
        button(f"CVSQ_UP_{cv['id']}", "+5", 838, yy + 5, 90, 30, COLORS["green"], TINY)

def draw_guards_tab():
    panel((14, 110, 400, 478))
    draw_text("CIVILIANS AND GUARDS", 28, 118, COLORS["gold"], SMALL)
    mil = sum(ranks[k][0] for k in army)
    draw_text(f"Population {population}: civilians {civilians()}, soldiers {army_total()}", 28, 146,
              COLORS["white"], TINY)
    draw_text(f"Militia (Rank 0) {mil}   Reserve {reserve_count()}", 28, 166, COLORS["white"], TINY)
    draw_text(f"Labour at {int(labor_mult() * 100)}%  Battle support {int(support_level() * 100)}%", 28, 190,
              COLORS["white"], TINY)
    button("EMUSTER", "EMERGENCY MUSTER (+5 militia)", 28, 220, 360, 34, (110, 80, 50), TINY)
    for i, line in enumerate(wrap_text("GUARDS defend one territory. GARRISON stands inside and "
            "defeats blockades and invasions there. PATROL sweeps the roads, clearing bandits before "
            "they ambush. Guards lower unrest and are best as cheap Rank 0-2 militia, spears and "
            "archers. They fight before the realm's own defences.", 46)):
        draw_text(line, 28, 276 + i * 17, COLORS["grey"], TINY)
    total = sum(1 for s in roster if s["duty"].startswith("grd"))
    draw_text(f"Guards posted: {total}", 28, 400, COLORS["gold"], SMALL)
    for i, t in enumerate([t for row in territories for t in row if t["owner"] == 1 and t["raid"] > 0][:4]):
        draw_text(f"Under threat: {t['name']} ({int(t['raid'])}s)", 28, 430 + i * 18, (230, 110, 90), TINY)
    draw_swatches("grd", 28, 548, team_colors["grd"], "GUARD SHIRT COLOUR")
    cpl = blevels["Command Post"]
    draw_text("Command Post L%d keeps each KEEP number posted." % cpl if cpl else "Build a Command Post to use KEEP numbers.", 28, 506, (190, 215, 235), TINY)
    panel((424, 110, 522, 478))
    draw_text("GUARDS BY TERRITORY", 436, 118, COLORS["gold"], SMALL)
    tl = owned_tiles(True)
    button("TERR_UP", "UP", 840, 114, 44, 26, f=TINY)
    button("TERR_DN", "DN", 890, 114, 44, 26, f=TINY)
    for i, (x, y) in enumerate(tl[terr_scroll:terr_scroll + 10]):
        yy = 146 + i * 43
        t = territories[y][x]
        pygame.draw.rect(canvas, COLORS["panel2"], (432, yy, 506, 40), border_radius=5)
        n = duty_count(tile_key("grd", x, y))
        draw_text(t["name"][:14], 442, yy + 4, COLORS["white"], TINY)
        draw_text(f"Guards {n}", 442, yy + 22, COLORS["gold"] if n else COLORS["grey"], TINY)
        button(f"GRD_MODE_{x}_{y}", t.get("guard_mode", "GARRISON"), 530, yy + 5, 110, 30,
               COLORS["blue"], TINY)
        button(f"GRD_DN_{x}_{y}", "-5", 650, yy + 5, 60, 30, f=TINY)
        button(f"GRD_UP_{x}_{y}", "+5", 780, yy + 5, 70, 30, COLORS["green"], TINY)
        dtk = tile_key("grd", x, y)
        button(f"DT_GRD_{x}_{y}", duty_target_text(dtk), 858, yy + 5, 76, 30,
               COLORS["blue"] if dtk in duty_targets else COLORS["panel2"], TINY)

def tile_name(pos):
    try:
        return territories[pos[1]][pos[0]]["name"]
    except Exception:
        return "?"

def draw_legions_tab():
    panel((14, 110, 300, 478))
    draw_text("LEGIONS (" + str(len(legions)) + "/4)", 28, 118, COLORS["gold"], SMALL)
    for i, L in enumerate(legions):
        y = 146 + i * 54
        n = duty_count("leg:%d" % L["id"])
        pygame.draw.rect(canvas, COLORS["green"] if sel_legion == L["id"] else COLORS["panel2"],
                         (22, y, 284, 50), border_radius=5)
        draw_text(L["name"], 32, y + 4, COLORS["white"], SMALL)
        draw_text(f"{n} soldiers  -  {L['mission'][:18]}", 32, y + 26, COLORS["grey"], TINY)
        buttons["LEG_SEL_" + str(L["id"])] = pygame.Rect(22, y, 284, 50)
    button("LEG_NEW", "NEW LEGION", 28, 372, 272, 34, COLORS["green"], TINY)
    draw_text(f"Reserve available: {reserve_count()}", 28, 420, COLORS["gold"], TINY)
    for i, line in enumerate(wrap_text("A legion is a named field army with a commander and a "
            "standing mission. It costs upkeep gold and needs 5+ fit soldiers. Low-loyalty "
            "commanders may ignore orders.", 36)):
        draw_text(line, 28, 450 + i * 16, COLORS["grey"], TINY)
    L = legion_by_id(sel_legion) if sel_legion else None
    draw_swatches("leg", 28, 540, (L.get("color") or team_colors["leg"]) if L else team_colors["leg"], "SHIRT COLOUR (this legion)", 10)
    panel((322, 110, 624, 478))
    if L is None:
        draw_text("Create a legion, then add soldiers and a mission.", 336, 130, COLORS["grey"], SMALL)
        return
    ids = duty_ids("leg:%d" % L["id"])
    draw_text(L["name"], 336, 118, COLORS["gold"], FONT)
    cmd = cmd_by_id(L["cmd"]) if L["cmd"] else None
    button("LEG_CMD", "COMMANDER: " + (cmd["name"][:22] if cmd else "none (T2)"), 336, 148, 290, 34,
           COLORS["blue"], TINY)
    for mi, mn in enumerate(MISSIONS):
        button("LEG_SETM_%d" % mi, mn.replace(" (all duties)", ""), 636 + (mi % 2) * 150, 118 + (mi // 2) * 28, 146, 25,
               COLORS["green"] if L["mission"] == mn else COLORS["blue"], TINY)
    if L["mission"] in MISSION_NEEDS_TARGET:
        button("LEG_TGT", "TARGET: " + (tile_name(L["target"]) if L.get("target") else "BEST IN REACH"), 336, 194, 290, 34, COLORS["blue"], TINY)
    elif L["mission"] == "Auto (all duties)":
        button("LEG_STANCE", "STANCE: " + L.get("stance", "BALANCED"), 336, 194, 290, 34, COLORS["blue"], TINY)
    else:
        draw_text("Covers ALL territories: rides to whichever needs it.", 336, 202, (200, 215, 170), TINY)
    draw_text("Status: " + L["status"], 636, 204, COLORS["white"], TINY)
    draw_text(f"Soldiers {len(ids)}   Strength {int(force_value(ids))}   At {tile_name(L['pos'])}",
              336, 240, COLORS["white"], SMALL)
    for i, kind in enumerate(UNIT_ORDER):
        y = 270 + i * 40
        n = sum(1 for sid in ids if by_id(sid) and by_id(sid)["kind"] == kind)
        pygame.draw.rect(canvas, COLORS["panel2"], (332, y, 604, 36), border_radius=5)
        draw_text(f"{kind}: {n}", 344, y + 10, COLORS["white"], SMALL)
        button("LEG_REM_" + kind, "-5", 740, y + 3, 90, 30, f=TINY)
        button("LEG_ADD_" + kind, "+5", 840, y + 3, 90, 30, COLORS["green"], TINY)
    button("LEG_DISBAND", "DISBAND", 336, 440, 110, 34, (130, 60, 50), TINY)
    dtk = "leg:%d" % L["id"]
    button("DT_LEG", duty_target_text(dtk) + (" soldiers" if dtk in duty_targets else ""), 454, 440, 190, 34,
           COLORS["blue"] if dtk in duty_targets else COLORS["panel2"], TINY)
    if L["mission"] == "Auto (all duties)":
        draw_text("AUTO: defends every territory, answers every", 656, 436, COLORS["white"], TINY)
        draw_text("ambush and blockade, covers all roads.", 656, 452, COLORS["white"], TINY)
        draw_text(f"Incidents handled: {L.get('done', 0)}   Upkeep ~{int(len(ids) * 0.4)}g per 20s",
                  656, 468, COLORS["grey"], TINY)
    else:
        draw_text("Upkeep: ~" + str(int(len(ids) * 0.8)) + " gold per 40s", 656, 450, COLORS["grey"], TINY)
    draw_text("ON CONTRACT", 336, 490, COLORS["gold"], SMALL)
    if not away:
        draw_text("No regiments are away.", 336, 516, COLORS["grey"], TINY)
    for i, a in enumerate(away[:3]):
        cnt = sum(k for _, k in a["taken"])
        draw_text(f"{cnt} {a['kind']} serve {a['employer']}  ({int(a['left'])}s left)", 336, 516 + i * 18,
                  COLORS["white"], TINY)

def army_button(key):
    global army_tab, army_filter, army_scroll, sel_soldier, state, terr_scroll, sel_legion, rank_filter
    global escort_size
    if key.startswith("ARMYTAB_"):
        army_tab = key[8:]
        terr_scroll = 0
    elif key == "ARMY_FILTER":
        army_filter = (army_filter + 1) % len(FILTERS)
        army_scroll = 0
    elif key == "ARMY_UP":
        army_scroll = max(0, army_scroll - 4)
    elif key == "ARMY_DN":
        army_scroll = min(army_scroll + 4, max(0, len(filtered_roster()) - 9))
    elif key.startswith("RANKF_"):
        rk = int(key[6:])
        rank_filter = None if rank_filter == rk else rk
        army_scroll = 0
    elif key.startswith("SOL_"):
        sel_soldier = int(key[4:])
    elif key == "NAV_ARMY":
        state = "ARMY"
    elif key == "TERR_UP":
        terr_scroll = max(0, terr_scroll - 5)
    elif key == "TERR_DN":
        n = len(convoys) if army_tab == "SECURITY" else len(owned_tiles(army_tab == "GUARDS"))
        terr_scroll = min(terr_scroll + 5, max(0, n - 10))
    elif key == "ESC_SIZE":
        escort_size = ESCORT_SIZES[(ESCORT_SIZES.index(escort_size) + 1) % len(ESCORT_SIZES)] \
            if escort_size in ESCORT_SIZES else 5
    elif key.startswith("CVSQ_UP_") or key.startswith("CVSQ_DN_"):
        cid = int(key[8:])
        cv = next((c for c in convoys if c.get("id") == cid), None)
        if cv is not None:
            if key.startswith("CVSQ_UP_"):
                take_escort(cv, 5, True)
            else:
                drop_escort(cv, 5)
    elif key == "LEG_STANCE":
        L = legion_by_id(sel_legion)
        if L:
            L["stance"] = STANCES[(STANCES.index(L.get("stance", "BALANCED")) + 1) % len(STANCES)]
    elif key.startswith("GRD_UP_") or key.startswith("GRD_DN_"):
        _, d, x, y = key.split("_")
        duty = tile_key("grd", int(x), int(y))
        if d == "UP":
            assign_duty(duty, 5, "guard")
        else:
            release_duty(duty, 5)
    elif key.startswith("GRD_MODE_"):
        _, _, x, y = key.split("_")
        t = territories[int(y)][int(x)]
        t["guard_mode"] = "PATROL" if t.get("guard_mode") == "GARRISON" else "GARRISON"
    elif key == "LEG_NEW":
        new_legion()
    elif key.startswith("LEG_SEL_"):
        sel_legion = int(key[8:])
    elif key.startswith("LEG_ADD_") or key.startswith("LEG_REM_"):
        L = legion_by_id(sel_legion)
        if L:
            duty = "leg:%d" % L["id"]
            kind = key[8:]
            if key.startswith("LEG_ADD_"):
                assign_duty(duty, 5, "legion", kind)
            else:
                ids = [s for s in roster if s["duty"] == duty and s["kind"] == kind][:5]
                for s in ids:
                    s["duty"] = "reserve"
    elif key.startswith("LEG_SETM_"):
        L = legion_by_id(sel_legion)
        if L:
            set_mission(L, MISSIONS[int(key[9:])])
    elif key in ("LEG_CMD", "LEG_MIS", "LEG_TGT", "LEG_DISBAND"):
        L = legion_by_id(sel_legion)
        if L:
            if key == "LEG_CMD":
                cycle_legion_commander(L)
            elif key == "LEG_MIS":
                cycle_mission(L)
            elif key == "LEG_TGT":
                cycle_target(L)
            else:
                disband_legion(L)
                sel_legion = legions[0]["id"] if legions else None
    elif key.startswith("CMD_HIRE_"):
        hire_commander(int(key[9:]))
    elif key.startswith("CMD_DISMISS_"):
        dismiss_commander(int(key[12:]))
    elif key.startswith("PING_VIEW_"):
        view_ping(int(key[10:]))
        if battle is not None and battle["result"] is None and battle.get("scn"):
            state = "BATTLE"
    else:
        return False
    return True

# -------------------- HELP, TUTORIAL AND PING BANNER ----------------------

help_page = 0
help_scroll = 0
help_prev = "KINGDOM"

HELP_PAGES = [
    ("BASICS", [
        "Build a settlement, raise an army and conquer the map.",
        "TOP BAR: KINGDOM, RECRUIT, ARMORY, RESEARCH, WORLD MAP, TREASURY, ARMY. The '?' opens this help, MENU opens saves and settings.",
        "RESOURCES: Gold, Food, Wood, Stone plus the raw materials for gear (Iron Ore, Copper, Tin, Charcoal, Leather). The top bar shows the main four; the ARMORY and TREASURY show the rest.",
        "Civilians work and pay taxes. Soldiers fight and eat. Too many soldiers means fewer workers, so keep a balance.",
        "One year passes every 60 seconds. Taxes, rent, convoys, raids and the war between kingdoms all run in real time, even while you read.",
        "A good first ten minutes: Farms and Houses, a Barracks, recruit a few soldiers, build a Lumber Camp and a Mine, craft a first spear and shield, then take the land next to yours.",
        "The TUTORIAL tab lists objectives that tick off by themselves."]),
    ("KINGDOM", [
        "Tap an empty tile to open the build menu; tap a building to upgrade, repair or demolish it. Trees, ponds and rocks on empty plots are scenery only.",
        "AGRICULTURE: Farm (food, leather, a little charcoal), Granary, Lumber Camp (wood and charcoal), Mine (stone, iron ore, copper and tin).",
        "HOUSING and TRADE: House raises population, Tavern lowers unrest, Market and Trade Post raise income and territory rent, Hospital heals the wounded faster.",
        "MILITARY: Barracks (infantry, spearmen, +30 capacity), Archery Range, Stables, Muster Yard, Town Garrison and Royal Drill Hall (raise your training cap).",
        "NEW - RECRUITING OFFICE keeps your army at the numbers you choose (see RECRUITING). COMMAND POST keeps legions and guard posts at the headcount you choose (see GUARDS).",
        "TRAINING GROUNDS slowly promotes soldiers each cycle, up to your training cap, and idle troops learn 20% faster per level.",
        "WATCHTOWER, WALLS and GATEHOUSE lower ambush risk, strengthen defences and appear on your battlefields as real structures.",
        "Upgrading a building raises its output. Damaged buildings (after a lost battle) work worse until repaired."]),
    ("MATERIALS", [
        "If crafting or research says you are missing something, the message now NAMES exactly what is short (for example 'Missing for Iron Spear: Charcoal 4').",
        "WHERE EACH MATERIAL COMES FROM (per 5-second production cycle):",
        "- Leather: Farms (one per two levels). Charcoal: Farms (a little) and Lumber Camps (2 per level), and later the Blast Furnace.",
        "- Tin: Mines (one per two levels) and Bronze Foundries. Copper and Iron Ore: Mines. Stone: Mines. Wood: Lumber Camps. Food: Farms and Granaries.",
        "TREASURY > RAW MATERIALS (buy 10): when a material is the only thing blocking you, buy ten of it with gold. It costs more than producing it, so use it to get unstuck, not as your main supply.",
        "RESEARCH tiers need refined metals plus charcoal. Check the cost line on the RESEARCH screen; the red text is what you still lack.",
        "Quotas (ARMORY > QUOTAS) craft items automatically when you hold fewer than the target. They only start a job you can pay for."]),
    ("RECRUITING", [
        "Recruit Infantry, Archers, Spearmen or Cavalry. Each needs its building (Barracks, Archery Range, Stables). DRILL turns a soldier into the next rank.",
        "AUTO-HIRE: on each unit card tap AUTO-HIRE and type a number on the number pad. Press OK. The Recruiting Office then hires soldiers until you have that many of that kind, and hires again whenever you lose some.",
        "Number pad: tap digits, DEL removes one, 0 or an empty box turns auto-hire off, CANCEL closes without saving.",
        "The Recruiting Office must be built (Military menu). Each level hires 2 per unit kind per cycle and the cycle gets shorter (12s, 9s, 6s, 3s).",
        "It never spends your last 20 gold or 30 food, never exceeds troop capacity or free population, and stops by itself when the army reaches your number.",
        "Ranks 6-8 cannot be drilled: survivors of real battles earn them. R0 is militia from EMERGENCY MUSTER.",
        "Every rank 0-8 is always listed, even when nobody holds it."]),
    ("ARMY & RANKS", [
        "Every soldier has a name, a look, a rank and exactly ONE duty: Reserve, Security (convoy escort), Guard or Legion.",
        "Only Reserve soldiers march in your main army. At least 3 always stay in Reserve.",
        "Rank badges: Rank 1-3 chevrons, 4-6 stars, 7 a crown, 8 a crown in a ring. In ARMY > ROSTER tap a rank to filter.",
        "About four in ten soldiers and commanders are women. They are drawn with narrower shoulders, a flared skirt and a belt, so you can tell them apart on the field and in portraits. Builds are lean, average or broad.",
        "Wounded men fight worse; bedridden men cannot fight until healed. Hospitals, Barracks and Supply Depots speed healing.",
        "Soldiers on Security, Guards and Legions wear the shirt colour you choose for that group (see SECURITY, GUARDS, LEGIONS) so you can spot them in battle."]),
    ("SKILL & DISC.", [
        "Skill grows steadily with every battle and drill (the same XP for every level, up to 10).",
        "Discipline climbs fast at first and gets far harder later; Rank 7-8 nerves are rare.",
        "Drilling at home stops at Skill 6 and Discipline 5. Skill 7+ and Discipline 6+ need real battles.",
        "Each Skill level unlocks an ability that fires by itself: Guard Up, Parry, Shove, Riposte, Feint, Bind, Flowing Counter, Masterstroke, Flawless Execution.",
        "Discipline decides how fast a squad obeys an order, how long it keeps fighting while tired and when it breaks and runs.",
        "Open a soldier in ARMY > ROSTER to see levels, XP and the next ability."]),
    ("COMMANDERS", [
        "The commander picks the plan and gives every order. You cannot control the battle - you choose who leads and how strong the army is.",
        "Each commander has a STYLE that decides which historical tactic they favour: Flank-Heavy, Headhunter, Attrition & Supply, Shock & Breakthrough, Missile-First, Ambush & Terrain, Counter-Puncher, Opportunist, Disciplined Anchor.",
        "A better commander (higher level) knows more tactics and orders, thinks faster, makes fewer random mistakes and reads the battle: horse, archers, shields and defence.",
        "SAFE CAVALRY: commanders no longer leave horsemen standing where they get run down. Horse near the enemy charge, ride around spears, or pull out when badly hurt.",
        "If your commander falls, orders are delayed until a replacement steps forward and the army fights worse.",
        "Hire up to 4 more commanders in ARMY > COMMANDERS and give them legions. Low loyalty means they may ignore orders."]),
    ("QRF", [
        "ARMY > QRF is a quick reaction force that waits at your home base. Set how many infantry, spearmen, archers and cavalry it holds (+5 / -5 per kind); with a Command Post, KEEP refills it from the reserve.",
        "When the commander calls for backup the QRF is assembled and marches from home to the fight. March time is about 4 seconds plus 2 seconds for every land on the road (half of before). The ping on the battle screen shows its ETA.",
        "The road must run over your own lands. A blockade on the road holds the column up while it lasts, and keeps the QRF at home when there is no other road. Break the blockade to free it.",
        "The commander also calls for backup when half the army can no longer fight (dead or routed), even if the odds look fair.",
        "QRF soldiers are not in your reserve, so they do not join your own conquests. At an ambush they attack the raiders while only the convoy security guards the wagons."]),
    ("MERCENARIES", [
        "ARMY > MERCS lists three companies for hire. Each has a size, rank, loyalty, contract length, a hire price and yearly wages. NEW OFFERS (60 gold) finds other companies; offers also refresh every year.",
        "Mercenaries are strong: high rank and their own good gear, shown with [M] in the roster and in dark red on the field. They need free barracks places, like any soldier.",
        "LOYALTY is low. It drops a little each year, a lot if you cannot pay the wages, and falls after lost battles; it rises after victories and with a BONUS. Under 40% they fight with less discipline. Under 35% some desert every year.",
        "CONTRACTS: when the contract years run out they leave with their gear. RENEW (in the last year) adds 2 years. RELEASE sends them away at once, with no refund."]),
    ("TACTICS", [
        "15 historical tactics, each with its own SHAPE on the battlefield (press FORMS in battle to see squad boxes and the tactic name). Harder tactics need a higher commander level.",
        "FEIGNED RETREAT: thin line, horse hidden on the rear wings. HAMMER AND ANVIL: wide centre, one tight mass of horse on a flank.",
        "FABIAN DELAY: loose, spread-out order. DOUBLE ENVELOPMENT: centre bowed forward, horse on both far wings (Cannae).",
        "WAGENBURG: a ring of wagons with archers and spears inside. AMBUSH FROM DEAD GROUND: everybody packed tight on one flank.",
        "OBLIQUE ORDER: slanted line, strong wing forward and the other held back. PINCER: centre set back, two horns reaching forward.",
        "FALSE GAP: a hole in the middle with horse and bows behind it. ROLLING FLANK: horse in a column of groups down one side.",
        "DEFENSE IN DEPTH: three lines - spears, foot, bows - with reserves far behind. COUNTER-CHARGE: horse in a wedge behind the line.",
        "SKIRMISH SCREEN: archers in a thin line in front. NIGHT / DAWN SURPRISE: dense assault columns. CROSSING THE T: archers curved into a crescent.",
        "A Disciplined Anchor foe will not fall for feints and lures. Each tactic also gives small damage or toughness bonuses."]),
    ("SECURITY", [
        "Every convoy gets its OWN security squad when it leaves a territory (ARMY > SECURITY). Set the size with SQUAD PER CONVOY (0, 5, 10, 15, 20).",
        "The squad prefers fast riders and Rank 2-3 troops. If bandits ambush the convoy the squad fights in a ring around the cart and you can watch if it has 3+ fit members.",
        "In the list of convoys add or remove 5 soldiers on one convoy. The squad returns to reserve when the convoy arrives. At least 5 soldiers always stay home.",
        "SHIRT COLOUR: pick one of 13 colours (or Default) at the bottom of the SECURITY tab. Escort soldiers wear it in every battle.",
        "HIRED ESCORT LEVEL buys extra mercenary protection for gold on top of your own squads."]),
    ("GUARDS", [
        "Guards defend one territory (ARMY > GUARDS). GARRISON stands inside and beats blockades and invasions. PATROL sweeps the roads and clears bandits before they ambush. Guards also lower unrest.",
        "+5 and -5 move soldiers between Reserve and a territory's guard post by hand.",
        "KEEP: tap KEEP on a territory, type a number, press OK. The COMMAND POST then tops the post up from the reserve whenever guards are lost or sent elsewhere. 0 turns it off.",
        "Command Post: each level adds 2 soldiers per post per cycle (cycles 11s, 8s, 5s, 4s). It never takes the last 3 from Reserve and ignores wounded men.",
        "Guards are best as cheap Rank 0-2 militia, spears and archers. They fight before the realm's own defences.",
        "GUARD SHIRT COLOUR at the bottom of the GUARDS tab sets what every guard wears in battle."]),
    ("LEGIONS", [
        "Legions are named field armies with a commander. New legions run AUTO (all duties): they defend every territory, ride to every ambush, relieve blockades and invasions and patrol the roads (fewer ambushes everywhere).",
        "STANCE: DEFENSIVE only protects; BALANCED also clears nearby free land when strong; AGGRESSIVE also raids rival kingdoms.",
        "You can still pick a fixed mission: Defend, Clear Factions, Siege / Capture, Raid / Blockade, Escort / Reinforce.",
        "Build one in ARMY > LEGIONS, add soldiers (5+ fit needed) and a commander. A legion costs upkeep gold.",
        "KEEP: on the legion screen tap KEEP, type a headcount and the Command Post refills the legion from Reserve after losses.",
        "SHIRT COLOUR: each legion has its own colour (13 to pick from). The default for all legions is shown when none is chosen.",
        "BACKUP: Auto, Defend and Escort legions that are ready (3+ fit soldiers, not already in a fight) answer calls for backup from ANY battle. See BATTLE SCREEN."]),
    ("SETTLEMENTS", [
        "On WORLD MAP select a territory you own (not the capital): build one settlement there.",
        "Watch Post: more warning and safer roads, towers on the field. Fort: a wall with a gate and towers. Village: more rent, houses to fight among. Supply Depot: bigger stock, faster healing, cheaper legions.",
        "A settlement is a tactical advantage for the GUARDS posted there: with 8 guards it works at full strength, empty it gives about a third. GARRISON mode adds 20%.",
        "In battle your settlement appears with a blue outline and a banner showing its type. Walls and towers give cover, troops path through the gate, houses give cover, Village and Supply Depot heal defenders.",
        "Every land you capture comes with SUPPLIES (food, gold and its local resource). The first convoy carries them home, so protect it.",
        "If an enemy takes a territory its settlement is lost."]),
    ("BATTLE SCREEN", [
        "Top: troop counts, the strength bar and the battle phase. Bottom left: your formation and the enemy's, the weather and the mud level.",
        "FORMS button: toggles squad boxes and the name of each side's formation. Blue boxes are yours, red the enemy's. By default they show during deployment and the first 14 seconds.",
        "PAUSE, SPEED 1-4x, ZOOM, pan arrows, RESET and SKIP (finish instantly). Zoom in for sword fights and names; zoom out for the whole line.",
        "Order flags above each of your squads show its current order. The log shows each order with the commander's reason.",
        "BACKUP: when you are outnumbered or a squad is breaking, the commander calls for legions. A gold arrow and 'LEGION NAME 12s' appear on the left edge. When the timer ends the legion marches in from the left edge with dust and a horn, and joins its squads.",
        "You can see every step: REQUESTING BACKUP banner, countdown, units entering, log line 'arrives with N units'. Only three calls per battle, 25 seconds apart.",
        "A legion that fights as backup earns XP, takes injuries and can lose soldiers like any other unit."]),
    ("FORMATIONS", [
        "HOLD and SHIELD WALL make squads form up: shield-bearers in a front line, spears in ranks behind, archers behind the line, horsemen guarding the ends.",
        "Big armies spread into a wide line with several ranks instead of clumping into a ball.",
        "Shields stop most arrows while the bearer stands still (about 80-90%); on the move only a quarter. Back shots get through.",
        "Troops without shields shelter behind the nearest shield-bearer and are covered too. A shield shelters at most two comrades, so the rest keep their place in the line.",
        "Cavalry never stand idle with an enemy close: they charge, flank or ride clear when badly hurt, and avoid riding straight onto spears.",
        "Smarter commanders read the field: shields up against archers, pikes against horse, hold the line when defending, ride down archers and chase a broken enemy."]),
    ("BATTLE ORDERS", [
        "REGIMENTS: every squad is now a REGIMENT (Infantry I, Infantry II, Spearmen, Archers, Cavalry...) of up to 70 soldiers, with its own morale, formation and order. Regiments think, commanders decide, individual soldiers just execute: soldiers have no plan of their own, they follow their regiment.",
        "COMMAND CHAIN: a Supreme Commander (your commander) leads. Big armies (about 100 soldiers and up) are split into 2 to 4 ARMIES (left wing, centre, right wing, and archers when very large), each led by the best officer in it. Kill an army commander and that army is slow and shaken until another officer takes over.",
        "DEPLOYMENT SCREEN: before a battle of 40+ soldiers you place each regiment. POSITION: LEFT, CENTER, RIGHT or RESERVE (held back behind the line). FORMATION: LINE, DEEP, SQUARE, WEDGE or LOOSE. WIDTH: NARROW (about 30 m, 5 ranks), STANDARD (60 m, 3 ranks), EXTENDED (90 m, 2 ranks) or VERY WIDE (120 m, 1 rank). AUTO DEPLOY lets your commander choose from his style and the plan. The little map shows both lines.",
        "WIDE lines cover more ground and stop flanking, but they are thin: weaker in the middle, easy to break through and slow to turn. DEEP lines are narrow but last. SQUARE has no flank and holds off horse. WEDGE hits hard on the charge. LOOSE order takes fewer arrows but loses in melee. Soldiers physically walk to their new places; nobody teleports. Gaps close, and when the front rank tires, rested men step forward.",
        "ORDERS (battle screen, ORDERS button): pick an ARMY or one REGIMENT, then HOLD, ADVANCE, ATTACK (a chosen enemy regiment, use NEXT TARGET), DEFEND (shields up), FLANK, REINFORCE (go to a friendly regiment), RESERVE, WITHDRAW, PURSUE or REGROUP. An army order covers its regiments, and a regiment order overrides it. AUTO gives control back to your commander. Orders take time to arrive: longer when the commander is far or has fallen.",
        "REFORM IN THE FIELD: with a regiment selected, FORM cycles its formation and - / + change its width. The soldiers re-form while they walk, so do it before contact."]),
    ("MORALE & LORE", [
        "MORALE (0-100) belongs to each regiment and to each army. A regiment holds while it is winning, rested, led and not outflanked. Morale falls with casualties, recent losses, tiredness, being hit in the flank or rear, and being surrounded. It rises with a leader or commander close by, a successful defence and fresh reserves arriving.",
        "CHAIN REACTION: when a regiment breaks, its neighbours lose heart and the enemy near them gains it. A fallen commander shakes the whole army; a fallen army commander shakes his wing. When an army's morale falls too low, all of it breaks and the battle is lost, even if many soldiers are still alive. A smaller army with good leaders and a good plan can beat a bigger one.",
        "RALLY: broken men that have run clear of the enemy for some seconds can turn again if a leader or commander is near and enough of the regiment survives. They come back shaken (morale 40), and a regiment can rally once (twice for veterans). Flight is the most dangerous time: pursuing cavalry kill many runners.",
        "WHAT THE HISTORY SAYS (this is what the AI follows): medieval armies were drawn up in three 'battles': van, main and rear, usually with the strongest in the main battle and a reserve behind. Archers worked with spears or stakes in front of them, and cavalry that charged steady spears or archers was wrecked (Bannockburn, Agincourt). Armies broke when casualties, flank attacks, a fallen leader and exhaustion removed trust, and routs spread when men saw their neighbours run. Rallying needed a visible leader and a formed body. Commanders often held back reserves, withdrew damaged units, and refused to chase a feigned retreat.",
        "HOW THE ENEMY THINKS: a commander looks at numbers, position, morale, tiredness and flanks about once a second. He masses against a thin section, rides horse for your flank or archers, braces spears when horse swing round, shoots a deep column, brings up reserves where the line is weakest, withdraws a shaken regiment, and rides down broken men. He is not perfect: a poor tactician sometimes misjudges.",
        "Known limits: there are no drag handles on the deployment map (use the POSITION, FORMATION and WIDTH buttons); taking the enemy command position is not yet a way to win."]),
    ("WEATHER", [
        "Every battle has weather, picked by terrain (SETTINGS > BATTLE SETTINGS can force one). It affects both sides.",
        "RAIN: the ground slowly turns to MUD. At full mud troops move about 30% slower and cavalry about 50% slower, charges hit up to 45% softer and arrows fly 8% shorter. Puddles appear, footprints turn dark and deep.",
        "STORM: heavy rain, mud builds twice as fast, arrows fly 22% shorter, lightning and thunder.",
        "FOG: archers lose about a third of their range. Everything looks pale and distant.",
        "SNOW: white ground, everyone moves about 7% slower and horse 12% slower; footprints show clearly.",
        "The weather line at the bottom of the battle screen shows the weather and the mud level. Mud also stays on the ground, so long fights get harder to move in.",
        "Marsh terrain is muddy from the start. Plan cavalry-heavy armies for dry ground."]),
    ("EFFECTS & SFX", [
        "PARRY: a gold ring and cross of sparks where blades meet. BLOCK: a wood flash and splinters on the shield, with an arrow stuck in it. SLASH: a swing arc on every hit, red and large on a critical hit. Falling soldiers crumple. Blood sprays.",
        "SETTINGS > BATTLE SETTINGS > COMBAT EFFECTS: FULL, BASIC or OFF (LOW graphics always uses the simple version).",
        "New sounds: parry clink, shield thud, critical hit, arrow whoosh, rain and thunder, backup horn, victory and defeat fanfares, building chime, coin, recruit call, gallop and a soft click on every tap.",
        "SFX VOLUME in battle settings scales all of them. Battle sounds fade as you zoom out.",
        "Blood, footprints, dropped weapons and fallen soldiers now last much longer. Set each lifetime separately in BATTLE SETTINGS: 30 sec, 90 sec, 3 min, 6 min, 15 min or NEVER."]),
    ("STRUCTURES", [
        "Each campaign tile builds its own battlefield: your land shows YOUR village (houses, barns, towers, walls). Enemy land shows a bandit camp, tribal camp, hamlet or castle. Rivers have a bridge that forms a chokepoint.",
        "Houses, walls, towers and wagons give cover. Barns and towers extend archer range. Fences, walls, wagons and rivers slow troops. Forests slow cavalry and shield troops from arrows. Roads speed marching.",
        "Walls with a gate: attackers and defenders steer toward the gate gap instead of crawling over the wall.",
        "Your settlements (Fort, Watch Post, Village, Supply Depot) appear in your battles outlined in blue with a banner. Defenders stand behind the wall.",
        "WAGENBURG puts a ring of real wagons on the field; they are cover for whoever stands behind them."]),
    ("DIPLOMACY", [
        "WORLD MAP > DIPLOMACY opens the two rival houses, Red March and Black Reach. Each has a ruler (with a nature: Warlike, Prudent, Greedy, Honourable or Treacherous), a relations bar, a treaty status and a rough read on its army.",
        "THEY PLAY BY YOUR RULES: a house earns gold, food and arms from its lands, pays upkeep for its army, trains soldiers one at a time, researches better arms (never far ahead of you) and keeps a mixed army of spear, infantry, archers and horse. Soldiers it sends to war are really gone from its home army, so a beaten army leaves it weak.",
        "SUPPLY CONVOYS: before a campaign a house sends a supply convoy with an escort to its front land (a small coloured wagon on the map). Raiders can plunder it, and your patrolling guards (GUARD mode PATROL, 3+ guards) on a bordering land may capture it. A convoy that is lost means a slower, weaker attack.",
        "STATUS: WAR (default), TRUCE (3 years), PEACE, ALLIANCE, VASSAL. OFFER PEACE or TRUCE when a house is war-weary or you are stronger. ALLIANCE needs peace and good relations. MARRIAGE costs 300 gold and binds the houses. TRADE PACT pays both sides. GIFT 200g raises relations. DEMAND VASSAL works only when you are 1.8x as strong and they are tired of war: they then pay tribute.",
        "RISKS: a Treacherous or Greedy ruler may BETRAY you when you look weak and relations are poor. A ruler can die; the heir has a new nature, treaties may be forgotten and a succession crisis can shake the house. A vassal rebels if you grow weak. Attacking a land of a house you are at peace with breaks the treaty and angers the other house. An ally sends troops when someone else invades you.",
        "The houses also fight each other and the bandits, tribes and free folk, and agree to truces when tired. Offers from the AI appear as a gold DIPLOMACY ! button on the map."]),
    ("PINGS", [
        "When guards, security squads or legions fight, a red PING banner appears on every screen. Tap it to watch the battle live. Ignore it and it resolves by itself after 45 seconds.",
        "A ping never expires while you are in a battle, menu or help screen. If you are already in a battle, the ping takes you back to it; finish or SKIP it first.",
        "Auto legions that answer a ping join the same battle. Backup legions arrive on the left edge while you watch.",
        "Enemy armies grow as you conquer land and as years pass."]),
    ("SETTINGS", [
        "MENU > SETTINGS: SOUND, AUTOSAVE (and its interval), GRAPHICS (HIGH or LOW), SCALING, FRAME RATE, saves.",
        "BATTLE SETTINGS: how long blood, footprints, dropped weapons and fallen soldiers stay; WEATHER (Auto, Clear, Rain, Fog, Snow, Storm); COMBAT EFFECTS; FORMATION OVERLAY (DEPLOY, ALWAYS, OFF); SFX VOLUME.",
        "LOW graphics and FAST scaling help older phones. Longer fade times use a little more memory.",
        "Tap the version number seven times in SETTINGS for the secret mod menu (it turns autosave off and marks saves as modded)."]),
    ("SAVING", [
        "MENU > SETTINGS has 3 save slots and 3 rolling autosaves. CONTINUE loads your newest save.",
        "Every save is checked after writing and keeps a .bak backup; a damaged file falls back to it.",
        "Autosave waits 20 seconds into a new game so it can never overwrite older progress.",
        "Saves live next to the game, outside the launcher's .cache folder, so updates keep them. New settings and auto-hire numbers are saved too; older saves load fine.",
        "Colours, auto-hire and KEEP numbers are part of the save.",
        "MULTIPLAYER (MENU > MULTIPLAYER): one phone taps HOST, the others tap JOIN on the same Wi-Fi or hotspot (pick the host from the list, or type its address). 2 to 4 kingdoms start at opposite sides; empty seats can be bots. Match games cannot be saved.",
        "In a match the MP button in the top bar opens diplomacy: declare war, propose alliance or peace, and trade goods with other players. You can only attack a rival you are at war with. Take a rival's capital and they are out; the last kingdom standing (or an allied group) wins.",
        "When a rival attacks your land you watch the battle live. Bots invade your lands too: defend them from the WORLD MAP like any invasion."]),
]

TUTORIAL = [
    ("Build another Farm", "KINGDOM: tap an empty tile, choose Farm.", lambda: buildings["Farm"] >= 2),
    ("Drill a soldier to Rank 2", "RECRUIT: DRILL a unit (needs a Muster Yard).", lambda: any(s["rank"] >= 2 for s in roster)),
    ("Craft an item", "ARMORY > Craft: pick an item and craft it.", lambda: bool(tutorial_done.get("craft"))),
    ("Research the next tier", "RESEARCH: unlock the next metal tier.", lambda: tech_tier >= 1),
    ("Change the tax rate", "TREASURY: pick another tax level.", lambda: tax_rate != 2),
    ("Capture a territory", "WORLD MAP: select land next to yours and attack.", lambda: sum(1 for r in territories for t in r if t["owner"] == 1) > 1),
    ("Post guards in a territory", "ARMY > GUARDS: +5 on one of your territories.", lambda: any(s["duty"].startswith("grd") for s in roster)),
    ("Escort a convoy", "ARMY > SECURITY: set SQUAD PER CONVOY.", lambda: any(s["duty"].startswith("esc") for s in roster)),
    ("Hire a commander", "ARMY > COMMANDERS: HIRE a candidate.", lambda: len(hired) > 0),
    ("Create a legion", "ARMY > LEGIONS: NEW LEGION, then add soldiers.", lambda: len(legions) > 0),
    ("Build a settlement", "WORLD MAP: select your land, pick a type, BUILD.", lambda: bool(tutorial_done.get("settle"))),
    ("Build a Lumber Camp or Mine", "KINGDOM > Farm menu.", lambda: buildings["Lumber Camp"] + buildings["Mine"] >= 1),
    ("Set an AUTO-HIRE number", "RECRUIT: AUTO-HIRE on a unit card (needs a Recruiting Office).", lambda: any(recruit_targets.values())),
    ("Keep a legion or guard post full", "ARMY: KEEP on a legion or territory (needs a Command Post).", lambda: bool(duty_targets)),
    ("Pick a shirt colour", "ARMY > SECURITY, GUARDS or LEGIONS: tap a colour swatch.", lambda: any(team_colors.values()) or any(L.get("color") for L in legions)),
]

UPDATE_LOG = [
    ("0.1", "Foundations", [
        "Settlement grid: build houses, farms, workshops, barracks and more on a tile map.",
        "Population, food, wood, stone, gold and metals tick every few seconds.",
        "Armory and crafting: weapons, armour and shields made from metals, with metallurgy tiers you research.",
        "Trade with travelling merchants."]),
    ("0.2", "UI polish", [
        "Scaling and layout fixes so every screen fits a phone.",
        "Bigger buttons, clearer tabs and readable text sizes."]),
    ("0.3", "Recruitment and battles", [
        "Tile-based building menu and a Recruitment tab for the four unit kinds.",
        "Real-time Battle Viewer: units walk, shoot, charge and die on a battlefield you can pan and zoom.",
        "Victory and defeat reports with losses and loot."]),
    ("0.4", "Ranks and commanders", [
        "Ranks 0-8 for every unit kind, with Skill and Discipline tables and training caps.",
        "A visible commander whose orders reach the squads after a discipline delay.",
        "Gear is drawn on soldiers (helmet, armour, shield, weapon). Sound effects added."]),
    ("0.4.1", "Menus and saves", [
        "Main menu, settings, save and autosave. A secret mod menu inside settings (autosave pauses while it is on).",
        "The commander fully controls strategy and tactics; the player only watches.",
        "A better commander picks better tactics. Performance work."]),
    ("0.5", "Economy and map", [
        "Treasury with taxes, unrest, territory rent and convoys that carry goods between lands.",
        "Ambushes and blockades, mercenary contracts, gear export and price events.",
        "A 9x6 world map with bandits, tribes and rival kingdoms. Formations, quotas and building icons."]),
    ("0.5.1", "Soldiers and wars", [
        "Named soldiers with faces and builds; militia are drawn from civilians.",
        "Army tab, injuries and healing, battle marks (blood, footprints, dropped weapons) and deeper skill.",
        "Rival kingdoms advance and attack each other on the map."]),
    ("0.5.2", "Commands and world", [
        "One roster with duties: Reserve, Security, Guards and Legions. Commanders can be hired.",
        "Battle pings you can watch (raids, blockades, ambushes). Villages, trees, effects and rank badges on the field.",
        "3 save slots plus 3 autosaves with backups, a Help and Tutorial, and bigger battles."]),
    ("0.5.3", "Tactics and structures", [
        "15 historical tactics and 9 commander styles.",
        "Skill (linear) and Discipline (exponential) XP with a 10-level ability tree.",
        "Battlefield structures: villages, barns, fences, walls, towers, bridges, camps and castles with cover, slows and range effects.",
        "All ranks 0-8 always listed; help pages rewritten; the update log appeared; raid ping fixes."]),
    ("0.5.4", "Convoys, settlements, formations", [
        "New Lumber Camp, Mine and Training Grounds (slow, steady drilling of troops).",
        "Women soldiers and commanders, with lean, average and broad builds.",
        "Security squads now escort each convoy rather than each territory.",
        "Settlements on your land (Watch Post, Fort, Village, Supply Depot): guards fight with a tactical advantage there.",
        "Captured land arrives with supplies. Legions are automatic: they defend, escort, relieve blockades and have a stance.",
        "HOLD makes real formations; shields stop most arrows when still; unshielded troops shelter behind shields.",
        "Smarter commanders. Quotas are picked from a drop-down list."]),
    ("0.5.5", "Materials, structures, weather, backup", [
        "Material fix: Leather, Charcoal and Tin have real sources; the Treasury sells raw materials; messages name what is missing.",
        "Recruiting Office (auto-hire up to a number) and Command Post (keeps legions and guard posts full), with a number pad.",
        "Historical formations have visible shapes for all 15 tactics, with squad labels (FORMS button); big armies hold in wide lines.",
        "Cavalry no longer stand where they get killed. Settlements show on the battlefield with banners; walls have gates troops use.",
        "Weather and mud, longer-lasting blood and footprints, a battle settings screen, parry / block / slash effects, many new sounds.",
        "Women have a different body shape. Shirt colours for security, guards and legions (13 colours).",
        "Legions answer calls for backup in battle and you watch them arrive. A much more detailed, scrollable Help."]),
    ("0.5.6", "Multiple battles, fixes, map overhaul", [
        "MULTIPLE BATTLES: attack several lands at once. Switch between running battles with the battle tabs at the top right of the field; the ones you are not watching keep fighting and report when they end.",
        "SEND % OF ARMY: on the world map, choose to send 100, 75, 50 or 25 percent of your free reserve so you can open a second front.",
        "No soldier can be in two battles. Battle pings and raids can be watched while other battles run.",
        "Fixed: the stray blue and red dashed lines across the field. Squad boxes are now small corner brackets with a label.",
        "Fixed: the notice banner no longer covers the fighting; the lower battle HUD no longer overlaps.",
        "Faster: no more full-screen tints for fog and storm, fewer rain and snow lines, lower caps on blood, footprints and dropped weapons.",
        "Tap the resource bar at the top to open a full breakdown of every resource, income and upkeep.",
        "Tap any structure in the build menu to inspect its cost, upkeep and benefits before you build it.",
        "Clearer unit models: helmets and shields on infantry, long spears, bows, horses with riders, plumed commanders.",
        "Units are slightly easier to tell apart: horses have legs and necks, spears have heads, archers carry drawn bows, infantry swords have hilts.",
        "WORLD MAP: scenery that follows the terrain (fields, trees, hills, marsh, rivers), thin faction borders instead of solid tiles, and settlement icons that grow with their level (village to town, fort to castle, with flags and chimney smoke).",
        "WORLD MAP roads: main roads (thick brown), dirt roads (thin), trade routes (gold dashes), supply lines (blue dashes), blocked roads (red cross) and enemy-held roads (red) in the Military layer.",
        "WORLD MAP layers: Political, Terrain, Military, Economy, Logistics and Security change the numbers shown on each land.",
        "WORLD MAP legions: your legions appear as banners with their soldier count; tap one for its commander, regiments, stance, destination and ETA. Crossed swords and flames mark raids.",
        "The update log is much more detailed and scrolls."]),
    ("0.5.7", "Cavalry, commanders, map camera", [
        "CAVALRY RAM: a horseman who has run up to speed slams into the enemy, hits much harder, knocks men flat (they lie stunned for a second or two and are shoved back) and can bowl over the men beside them. Braced pikes and shield walls resist, and may wound the rider. Cavalry are also a little tougher (150 HP, 18 damage).",
        "SMARTER COMMANDERS: they press a weak enemy instead of waiting, and know how many men each squad really has: a handful of spearmen or infantry will hold with the main line instead of charging alone, and a few horse will not charge a crowd.",
        "STALEMATES: if nobody dies for 40 seconds, the commander orders the line forward.",
        "BATTLE STATS: survivors in the result now count only the soldiers you brought, not your whole army.",
        "FORGING is easier: material costs are 25 percent lower, crafting is 30 percent faster, and Masterwork needs a population of only 20.",
        "WORLD MAP CAMERA: zoom with the + and - buttons (or the mouse wheel), drag to pan, double-tap a land to zoom in on it, 1x resets.",
        "TERRITORY DETAILS: a DETAILS button on any land opens five tabs: Overview, Economy, Military, Settlements and Logistics (route length, travel time, ambush risk, security and capacity).",
        "CONVOY WAGONS: in ambush battles the convoy's wagons stand on the field and the escort rings them, archers inside, spears and swords outside, horse on the flanks.",
        "OPTIMIZATION: unit separation (the heaviest part of a battle step) visits each close pair once and is about a third faster.",
        "More arrives next: tolls, ransoms and multiple field commanders are still on the list."]),
    ("0.5.8", "Leaders, joining battles, more buildings", [
        "FIELD LEADERS: the commander names the best soldier of every squad (highest rank, then skill and discipline) as its leader, marked with a pennant. Soldiers near a living leader hit 7% harder and their squad breaks later. When a leader falls the squad is shaken, and 6 seconds later the next best man takes over. You see it in the battle log.",
        "BATTLE JOINING: a legion within 4 lands of a battle marches to join it, even if you are not losing. You get a PING and a banner, and the second army arrives from your rear as its own squads (shown as Infantry+, Archers+, and so on) that the commander directs. Its cavalry swing round the enemy's weaker flank.",
        "BIG ARMIES: far more of your soldiers are drawn as separate units now (merging starts above 110 soldiers instead of 60), and any merged unit shows an x number for how many soldiers it stands for.",
        "CONVOY DEFENCE: escorts in an ambush stay with the wagons and fight from the ring while backup is on the way, instead of charging out.",
        "LEGIONS SPREAD OUT: idle Auto legions each take their own post instead of all piling onto the riskiest road.",
        "13 NEW BUILDINGS. Homes: Cottage, Townhouse. Food: Fishing Hut, Orchard, Windmill, Hunting Lodge. Crafts: Tannery, Charcoal Kiln, Carpenter, Stonemason, Weaver. Armory side: Armorer (crafting 10% faster and 5% cheaper per level). Army: Quartermaster (upkeep 15% lower per level).",
        "RANSOM: beaten enemies who cannot escape are held and bought back; the report shows the gold.",
        "TOLLS: every delivered convoy pays gold for each Trade Post level and each Fort or Supply Depot on its road.",
        "Faster battles: a lighter unit-separation pass and fewer wasted calculations."]),
    ("0.5.9", "Doctrine, squads, waves", [
        "DOCTRINE TREE (RESEARCH > DOCTRINE): five strands of four nodes each. WEAPONS: Blunt Weapons, Throwables, Pole Arms, Great Weapons. ARMOR: Chainmail, Plate, Angled Plates, Reinforced Shields. TRAINING: Parry Training, Longbow Draw, Drill, Veteran Riders. FORMATIONS & TACTICS: Front Archers (archers deploy ahead of the line and fall back as the foe closes), Shield Locking, Signal Horns, Combined Arms. COMMANDER: Survival Tactics (badly hurt soldiers leave the line to live), Field Medics, Bodyguard, Veteran's Eye. Each node needs the one before it.",
        "NUMBERED SQUADS: big groups split into two squads. Every leader carries a banner with the squad's number, and the commander gives each its own job, such as one infantry squad charging while the other flanks.",
        "BACKUP ON REQUEST ONLY: legions no longer wander into a battle. They march when the commander calls for backup (you are outnumbered or a squad is breaking). The WHOLE legion comes, including its commander, who leads it on the field. A ping and a moving line show which legion is answering and which squad it is heading for.",
        "SPEARMEN AND INFANTRY: spearmen form the front rank with infantry right behind them. Infantry standing behind a spearman strike past his shoulder instead of pushing through.",
        "FEWER CLUMPS: attackers spread over the enemy line instead of all hunting the same man, and soldiers now turn to face the foe they are fighting.",
        "CONVOY SECURITY stays by the wagons for the whole fight, only hunting a lingering foe after the first minute.",
        "FIELD SIZE SETTING (Settings > Battle): limit how many units appear at once. The rest wait in reserve and come in as a new wave once half the current wave has fallen. Both sides use waves, and the log announces each one.",
        "UPGRADES TO LEVEL 8 for homes, farms, camps, crafts, defences, Barracks, Market and other buildings whose effects grow. Buildings that only unlock something (Stables, Archery Range, forges and the like) no longer show an upgrade button.",
        "SCROLLING: drag a finger up or down (or use the mouse wheel) to scroll lists, help pages and dropdowns.",
        "Coming in 0.6.0: LAN multiplayer."]),
    ("0.6.0", "LAN multiplayer", [
        "MULTIPLAYER (MENU): host a match on your Wi-Fi or hotspot, or join one from a list of hosts found on the network (or type the host's address). Everyone needs the same version.",
        "2 TO 4 KINGDOMS: your capital starts on one side of the map and your rivals' on the opposite sides. Empty seats can be filled with bots. Losing your capital knocks you out; the last kingdom standing, or a group of allies, wins.",
        "FASTER PACE: in a match your economy and building run twice as fast, and every kingdom starts with extra supplies.",
        "DIPLOMACY (MP button, top bar): declare war, propose alliance or peace, end an alliance. You may only attack a rival you are at war with, and allies cannot be attacked.",
        "TRADING: offer goods for goods to another player. Your goods are held until they answer and returned if they decline.",
        "BATTLES BETWEEN PLAYERS: the attacker fights on their own phone, with the defender's home army (plus a small garrison) as the enemy. The defender watches the fight live and takes the losses; the land changes hands when the attacker wins.",
        "BOTS expand, declare war after the first minutes and invade your lands like the old AI kingdoms. Defend from the WORLD MAP, or the garrison tries alone when the timer ends.",
        "ALL SOLDIERS SHOWN: the UNITS ON FIELD setting decides how many fight at once, the rest arrive in waves (0.6.1 removed the 'x2' merging for good).",
        "STRONGER OVER TIME: every year of service gives each soldier experience (skill up to 6, discipline up to 5 without fighting), while hostile lands grow up to 40% tougher over the years.",
        "If a player leaves, a bot takes over their kingdom. Matches cannot be saved. Not in this version: more than one fight per land at once, and trading with bots."]),
    ("0.6.1", "Mercenaries, your commander, fixes", [
        "MERCENARIES (ARMY > MERCS): hire companies of strong, well-armed sellswords. They have low loyalty and a contract of 1 to 3 years, after which they leave. Pay wages, win battles and give bonuses to keep them. Under 35% loyalty they desert.",
        "YOUR COMMANDER (ARMY > COMMANDERS > CUSTOMISE): choose gender, skin, hair colour and style, beard, build, cloak colour and name. You see the look in the Army tab, on the settlement and on the battlefield.",
        "JOINING A BATTLE: tap CONQUER on a land where a legion is fighting (or marching to fight) and you watch that same battle, with your army marching in from the rear. If the field is full, the rest wait for the next wave.",
        "NEVER 'x2': every soldier is its own unit. Extra soldiers come in the next wave.",
        "BIGGER ENEMY ARMIES: hostile armies are no longer stopped at 67 units. They keep growing with your land and the years, up to 220.",
        "SMARTER COMMANDERS: an idle squad goes to help a neighbour that is being overrun, and a squad swamped by a crowd closes its shields and waits for the line.",
        "UNIQUE NAMES: every land has its own name. Old saves that had repeated names are fixed when loaded.",
        "UPDATE LOG: the version list now scrolls (EARLIER / LATER), so every version back to 0.1 can be read.",
        "SCROLLING: lists scroll without pressing the first thing; a tap counts when you lift your finger, and only if you did not drag.",
        "MULTIPLAYER FIXES: bots expand and attack more slowly (war after 2.5 minutes, capitals left alone for the first 5 minutes of war, one march against you at a time). A bot can only march on a land it really borders, so a capital surrounded by your own land is safe.",
        "GRAPHICS: soft shadows under soldiers, and your commander is drawn with the face and cloak you chose (shadows are off on LOW graphics)."]),
    ("0.6.2", "QRF, waves, no more freezes", [
        "QRF (ARMY > QRF): a standing reaction force held at home. When backup is called it is assembled and marches from your home base to the fight. March time depends on the distance, and blockades on the road hold it up or stop it leaving.",
        "BACKUP AT AMBUSHES: reinforcements now attack the raiders. Only the convoy security stays by the wagons.",
        "HALF THE ARMY DOWN: when half of your units are dead or routed the commander calls for backup whatever the odds.",
        "FREEZE FIXED: battles that run without you (legion fights whose ping ran out) used to be simulated in one go, which could freeze the game for seconds. They are now played a little every frame.",
        "WAVES FIXED: a new wave tops the field up to the UNITS ON FIELD limit and never past it (before it could add a full wave on top of the survivors).",
        "SLOWER ENEMY ADVANCE: enemy armies march at a walk until the lines are close (cavalry at a trot). Charges are still fast.",
        "SMARTER UNITS: spearmen turn on cavalry, infantry go for nearby archers, archers stop wasting arrows on shielded men, and everyone finishes the wounded first.",
        "OPTIMISATION: quicker battle simulation, about 25% faster in big fights (the push-apart pass runs every second step in big fights and the commander's position is worked out once per step).",
        "Known limits: the QRF works from the home base only, and mercenaries and the QRF are not used by AI kingdoms."]),
    ("0.7.0", "World atlas, new models", [
        "WORLD ATLAS (WORLD MAP > WORLD ATLAS): three levels. World level shows 16 continents (Valdoria, Norhaven, Ashenreach, Eldermere, Solmara, Drakemont, Westervale, Kharadun, Myrenth, Thalassor, Ostaria, Veyrholm, Caelthorn, Rhovania, Umberfall, Aetheris). Tap one to open its territories with borders and ownership colours, then tap a territory for terrain, roads, rivers, resources, garrison and economy / military / build / logistics tabs. The < button goes back one level.",
        "POWERS: 8 kingdoms with their own military identity (Valoria shield walls, Aurelion heavy cavalry, Eldoria longbows, Dravenn polearms, Veymark crossbows, Kharvos siege, Rhovar skirmishers, Myrath elite swordsmen) plus Tribes, Nomads, Raiders, Outlaws, Bandits, Mercenaries and unclaimed land. Borders slowly shift over the years.",
        "Valdoria is your live campaign map. Other continents are generated when first opened and are an atlas for now: you cannot yet march on them, and their kingdoms do not yet change the battles.",
        "MODELS: soldiers are now drawn as little people with legs, tabards, armour textures by tier (quilted, studded, mail, plate), round, heater and kite shields, helms, swords, axes, maces, spears with pennons and bows with quivers. Cavalry have a proper horse (coat colours, legs that gallop, mane, tail, barding for armoured knights) and a lance rider. Models appear when zoomed in and on MEDIUM and HIGH graphics.",
        "Name labels in battle only show for squad leaders and officers until you zoom in a lot.",
        "FIXED: troops placed in the QRF tab no longer disappear after a while."]),
    ("0.7.1", "One map, a living world, better horses", [
        "ATLAS AND MAP ARE ONE: tapping Valdoria in the WORLD ATLAS opens your real campaign map, and the other continents now use the same tile look (terrain scenery, kingdom-coloured borders, castles and villages, caravans on the roads, waving flags). The campaign map has a WORLD ATLAS button to go back up.",
        "BETTER ATLAS: the world level is a painted atlas with coastlines, shallows, forests, mountains, dunes, volcanoes and rivers, with sparkling water and sailing ships.",
        "KINGDOM IDENTITY: Red March fights like Myrath (elite swordsmen) and Black Reach like Dravenn (spears and pikes). Their armies are mixed and toughened to match.",
        "HORSE REDRAWN: a proper side-on horse with arched neck, head, mane, tail, galloping legs, barding for armoured knights and a rider with couched lance and pennon.",
        "A LIVING BATTLEFIELD: textured ground with a dirt track, flowers and grass, grass and trees that sway, flocks of birds, drifting leaves, houses with chimney smoke, waving tower flags and wavy crop fields (off on LOW graphics).",
        "Known limits: other continents cannot be invaded yet, and only Red March and Black Reach carry a kingdom identity so far."]),
    ("0.7.2", "Big battlefield, medics, bodyguards", [
        "BIGGER BATTLEFIELD: the battle map is now 1600x880 (about 2.6x the area), so squads can swing wide and flank from the far side. Formations are spread out (less compact), cavalry takes the wings, and the maps have more trees, rocks and ponds with terrain-specific ground (crop fields on plains, leaf litter in forests, rock outcrops on hills, reeds in marsh).",
        "FIELD MEDICS (research Field Medic): medics walk behind your army, run to wounded and pulled-back soldiers and heal them. They flee from enemies and can be killed.",
        "BODYGUARDS (research Body Guard): heavily armoured guards stay beside your commander and fight anything that comes close.",
        "SURVIVAL TACTICS: badly hurt soldiers now step back behind the formation and keep fighting from there instead of leaving the battle.",
        "QUOTAS: tap SET to type any number you like, no limit. FORGES: Workshop, Blacksmith, Bloomery, Bronze Foundry, Pattern Forge, Finery Forge and Blast Furnace can now be upgraded to level 8, and their output grows with every level.",
        "QRF: arrival times are 50% faster.",
        "KINGDOM TAB: your kingdom now sits in a forest clearing with birds and fireflies. Gold and big numbers are shortened (12.3k, 1.2M) so they never overflow.",
        "SKIP no longer freezes the game: the rest of the battle is simulated a slice at a time with a SIMULATING bar.",
        "SOUND: more realistic impacts (flesh, wood, mail, plate), whooshes, volleys, grunts, roars, galloping, brass horns and footsteps with several variants. They are built a little at a time after start so the game does not stall.",
        "GRAPHICS: new MEDIUM setting (LOW > MEDIUM > HIGH). Overlapping buttons and text were fixed across the menus, the WORLD ATLAS buttons, the back button and the ping banner (now a small strip bottom-right).",
        "Known limits: medics and bodyguards are only tested in simulation, not yet on a real device; the sound build time on Pydroid is untested."]),
    ("0.7.3", "Living AI kingdoms and diplomacy", [
        "AI KINGDOMS NOW PLAY LIKE YOU: Red March and Black Reach have a treasury, food and arms, upkeep, a training queue, research (kept near your own tier), a real standing army and war weariness. The soldiers they send to war come out of their home army, so a defeated army leaves them weak, and their strength follows their economy, not a dice roll.",
        "SUPPLY CONVOYS: before a campaign a house sends an escorted supply convoy to the front (a coloured wagon on the WORLD MAP). Bandits and tribes can plunder it and your PATROL guards can capture it; a lost convoy means a slower, weaker attack.",
        "DIPLOMACY (WORLD MAP > DIPLOMACY): peace, truce, alliance, royal marriage, trade pact, gifts and vassalage; AI offers show as a gold button. Houses have rulers with natures; they can betray you, die and be succeeded, and vassals can rebel. Allies send troops to help when you are invaded.",
        "BALANCE: AI armies always keep spearmen and infantry in the mix, tech adds only +5% power per tier, they never commit more than half their army, they only attack when they judge they can win, and they keep pace with your size but never beyond their income.",
        "AMBUSH BACKUP: relief troops at a convoy ambush now always attack. They no longer take random defensive orders; only the escort guards the wagons.",
        "Known limits: only the two campaign houses have the full AI. The other six kingdoms of the atlas are not simulated yet, and other continents cannot be invaded."]),
    ("0.7.4", "Battle system: regiments, deployment, morale and commanders", [
        "REGIMENTS AND ARMIES: squads are now regiments of up to 70 soldiers, each with its own morale, formation and order. Armies of 100+ are split into 2-4 armies led by their own commanders, under the supreme commander. Regiments think, commanders decide, soldiers execute.",
        "DEPLOYMENT: a new screen before battles of 40+ soldiers: set each regiment's position (left, centre, right, reserve), formation (line, deep, square, wedge, loose) and width (narrow to very wide). The enemy deploys by its own commander's style.",
        "REAL FORMATIONS: wide lines are thin but cover more, deep lines last, squares stop horse, wedges break lines. Soldiers walk into place, close gaps and rest the front rank by swapping tired men for fresh ones.",
        "MORALE: regiment and army morale (0-100) from casualties, tiredness, flanking, being surrounded, leaders nearby, winning and reserves. Routs spread to neighbours, commander deaths shake armies, broken regiments can rally, and a broken army loses the battle.",
        "ORDERS: a new ORDERS button opens the command panel: hold, advance, attack, defend, flank, reinforce, reserve, withdraw, pursue, regroup, for an army or one regiment, with delays by distance. FORM and width can be changed in the field. AUTO hands control back.",
        "TACTICAL AI: the enemy (and your commander when you give no order) judges the field: masses on thin sections, flanks with horse, braces spears against horse, shoots deep columns, sends reserves to weak sections, pulls back shaken regiments, ignores feigned retreats and chases broken men. Poor commanders misjudge.",
        "RESEARCH: medieval battles were fought in van, main and rear battles with archers behind spears or stakes, rested reserves and routs that spread when neighbours fled. The help pages BATTLE ORDERS and MORALE & LORE explain it.",
        "Known limits: no drag handles on the deployment map, taking the enemy command position does not win a battle yet, and the speed of 500-a-side battles is only tested in simulation, not on a phone."]),
    ("0.7.5", "4x battlefield, clear effects, continent shapes, world powers", [
        "BATTLE MAP 4x: the battlefield is now four times the area (3200x1760). Armies still start 320 px apart, flank rides are longer, and the camera frames the action. Ground uses a seamless tile and scenery is drawn only when visible, so large battles stay smooth.",
        "EFFECTS: a new CLEAN effects mode (default) thins out dust, hit rings and sparks as the fight grows, so you can see the soldiers. FULL, BASIC and OFF are still in Settings.",
        "WEATHER: rain and storms with depth layers, wind slant, splashes and lightning; snow in three parallax layers; drifting fog.",
        "WORLD MAP: the zoom buttons (+, -, 1x) are no longer hidden under the WORLD ATLAS button, so you can zoom out again.",
        "CONTINENTS: territories now follow each continent's real outline, with shallow water and a beach along the coast.",
        "KINGDOM ARMIES: the garrisons of a kingdom's lands now add up to its army (border lands hold more) instead of 100 each.",
        "DESTROYED KINGDOMS: a fallen kingdom shows a DESTROYED card and cannot be talked to or declared on.",
        "DECLARING WAR: the kingdom now answers, ends trade and marriage, and starts mustering an army at once.",
        "LEGIONS: six mission buttons (no more cycling back to Auto). Defend and Escort cover ALL territories, and legions pick the neediest land or best target themselves. Siege and Raid still take a chosen target.",
        "WORLD POWERS: the six other kingdoms now grow, conquer, and can be destroyed each year. A new WORLD POWERS screen (inside DIPLOMACY) lets you gift, trade, ally, declare war or make peace, with news of their wars.",
        "Roadmap: sieges arrive in 0.7.8, naval warfare and sea travel between continents in 0.8. Until then overseas war is diplomatic only.",
        "Known limits: effects and weather were tuned on the test renderer, not on a real phone. Regiment drag handles on deployment are still missing.",
    ]),
    ("0.7.6", "Big-battle speed, shock cavalry, real archery, solid structures", [
        "SPEED: target picking uses a spatial grid, armies of 480+ run on a longer simulation step, and far-away soldiers in big battles are drawn as cheap two-shape sprites. 400 and 500 a side should run far smoother; the bigger the army the bigger the gain.",
        "START FURTHER APART: armies now begin roughly 1100 px apart and have to march into contact, so flanks, archers and reserves have room to work. The default camera shows the whole field.",
        "STRUCTURES ARE SOLID: houses, barns, towers, walls, huts, tents, wells and wagons block movement (soldiers slide round the ends, gates stay open); fences and stakes stop horses only, and a horse that hits stakes is hurt and stunned. Buildings, walls and towers stop arrows. Cover is stronger: houses 35%, walls 50%, towers 45% plus longer archer range.",
        "CAVALRY (research: heavy cavalry won by shock, not by crashing into a wall of points; couched lance momentum, morale shock, flanks and rear, horses balk at braced spears and stakes, light horse ride down broken men): horse are stronger (190 hp, 21 damage, faster). A charge hits harder the longer the run-up (up to 2.2x), flank hits +20%, rear hits +40%, a charge that lands also shakes the regiment's morale. Braced spears and shield walls can make a horse refuse. Riders hit routing men for +50%.",
        "ARCHERS (research: no drilled volleys, each man shoots in his own time, two quivers of about 24 arrows, aimed close shots do far more than lobbed long ones, wet strings in rain, arrows wasted on plate): each archer carries 36-44 arrows and falls back behind the line when empty (a dagger if cornered). Close shots hit up to +25%, long lobs only 65%. Rain and storm slacken strings (12% / 25% of shots fail). Archers pick lightly armoured targets before plate. Starts are staggered so there are no synchronised volleys.",
        "VALDORIA: the home continent now has the shape of its own coast on the world map, with sea, shallows and beach. Every territory, owner and saved game stays exactly as it was; only the layout changed.",
        "UI: notices no longer cover the WATCH battle bar at the bottom of the screen.",
        "Known limits: speed was measured on a desktop test renderer, not on a phone. The Valdoria tiles near the coast are a little tighter than inland ones.",
    ]),
    ("0.7.7", "Pre-siege update: real forts, castles, villages, path finding, new sound", [
        "PATH FINDING: soldiers no longer pile up against walls. They route round walls, towers and buildings, and enemies use the gate of a fort or castle to get inside.",
        "REAL STRONGHOLDS: the enemy Castle is a walled compound with corner and gate towers, a gate, keep, barracks, stable and hall. Your Fort is a real fort whose size grows with its level; Watch Posts have towers. Walls and buildings are drawn so you can tell what they are at a glance (stone courses, battlements, banners, roofs, timber gates, name plates).",
        "GARRISONS: archers stand on the walls and in every tower, guards hold the gate, and infantry wait in the yard; extra men stay outside. Wall archers shoot from fixed posts with extra range. A Fort of higher level holds more men. Watchtowers are manned by archers.",
        "VILLAGES: your village has houses with residents who wander about and run indoors when soldiers come near. A village with Walls gets a palisade with gates; its Watchtower level decides how many archers man it.",
        "SOUND: a new set of sounds built from filtered noise, metallic ringing, deep drum thuds, brass horns, hoof-beats, rain and thunder replaces the old beeps. Hits have several variants and big battles get a crowd roar.",
        "SPEED (Total War style): soldiers far from any contact think every 2nd or 3rd step instead of every step, on top of the 0.7.6 grid and crowd drawing. Battles of 400-500 a side step about 25% faster than 0.7.6 on the test renderer.",
        "Coming in 0.7.8: sieges (ladders, rams, gates, breaches). 0.8: naval warfare and sea travel between continents.",
        "Known limits: speed was measured on a desktop test renderer, not on a phone. Sound is built when the game starts, so launch takes about a second longer.",
    ]),
    ("0.7.7.1", "Path finding rewrite, 2x walls, real gates, soldiers on the walls", [
        "PATH FINDING: soldiers now plan routes on a grid that knows how wide a man (and a horse) is. They go round walls, buildings and through gates, never try gaps too narrow for them, and shake loose and re-plan if they stall for a second. Groups share routes, so big armies stay cheap.",
        "NO MORE WALKING INTO WALLS: a spot inside a wall or building (a formation slot, a target on the wall) becomes the nearest open ground, so formations stop at the wall instead of marching into it.",
        "WALLS 2x: walls are twice as thick, towers twice as large, and the Castle, Fort and walled village are bigger. Houses, barns, huts, tents, wells and watchtowers are scaled up so they fit men properly; keeps, barracks, stables and halls are about twice the size.",
        "GATES: every fortress has a gate 92 px wide between two gate towers, wide enough for a column and for cavalry. Garrison guards wait further inside so the lane stays open.",
        "ON THE WALLS: archers stand on the wall-walk and in the towers (on the structure itself, no longer pushed to its side).",
        "Known limits: soldiers do not yet climb walls or break gates (sieges come in 0.7.8). Men do not queue at a gate, so a very large force can jam at it.",
    ]),
    ("0.7.7.2", "Crash fix and early wall detection", [
        "FIXED a crash in battle (AttributeError: Soldier has no attribute uid). Every soldier now gets an id when a battle starts.",
        "SEEING WALLS EARLY: soldiers now check the whole way to their goal a couple of times a second, so they start walking round a wall or through a gate from far away instead of walking up to it first.",
        "Moving targets: if the goal moves while a unit follows a route, the route is re-checked and re-planned when the way is shut.",
        "Path finding follows the usual RTS approach: one search on a grid that knows how wide a man is, routes shared between nearby soldiers heading the same way (like a flow field), and a limit on how much searching is done per step to keep big battles smooth.",
    ]),
]

LOG_PAGE = len(HELP_PAGES) + 1
log_sel = len(UPDATE_LOG) - 1
log_top = max(0, len(UPDATE_LOG) - 8)

def tutorial_status():
    out = []
    for i, (label, _hint, fn) in enumerate(TUTORIAL):
        try:
            ok = bool(tutorial_done.get(str(i))) or bool(fn())
        except Exception:
            ok = False
        if ok:
            tutorial_done[str(i)] = True
        out.append((label, ok))
    return out

def draw_help():
    global help_scroll, log_top
    canvas.fill((38, 42, 36))
    draw_text("HELP, TUTORIAL & UPDATE LOG", 24, 14, COLORS["gold"], FONT)
    button("HELP_BACK", "BACK", 850, 8, 96, 34, COLORS["panel2"], SMALL)
    names = [p[0] for p in HELP_PAGES] + ["TUTORIAL", "UPDATE LOG"]
    for i, n in enumerate(names):
        button("HELP_TAB_%d" % i, n[:13], 14 + (i % 9) * 104, 50 + (i // 9) * 32, 101, 28,
               COLORS["green"] if help_page == i else COLORS["panel2"], TINY)
    panel((14, 150, 932, 394))
    if help_page < len(HELP_PAGES):
        title, lines = HELP_PAGES[help_page]
        draw_text(title, 34, 158, COLORS["gold"], FONT)
        items = []
        for ln in lines:
            parts = wrap_text(ln, 100)
            for k, part in enumerate(parts):
                items.append((part, 21))
            items[-1] = (items[-1][0], 29)
        top = max(0, min(help_scroll, max(0, len(items) - 1)))
        help_scroll = top
        y = 192
        shown = 0
        for (txt, hh) in items[top:]:
            if y + 20 > 540:
                break
            draw_text(txt, 34, y, COLORS["white"], SMALL)
            y += hh
            shown += 1
        more = top + shown < len(items)
        button("HELP_UP", "UP", 880, 154, 56, 30, COLORS["panel2"] if top > 0 else (60, 60, 56), TINY)
        button("HELP_DN", "MORE", 800, 154, 70, 30, COLORS["green"] if more else (60, 60, 56), TINY)
        draw_text("(scroll)" if (more or top > 0) else "", 740, 162, COLORS["grey"], TINY)
    elif help_page == len(HELP_PAGES):
        st = tutorial_status()
        done = sum(1 for _, ok in st if ok)
        draw_text("TUTORIAL", 34, 172, COLORS["gold"], FONT)
        draw_text(f"{done}/{len(st)} complete. Objectives tick off by themselves.", 200, 178, COLORS["white"], TINY)
        nxt = next((i for i, (_, ok) in enumerate(st) if not ok), None)
        for i, (label, ok) in enumerate(st):
            x = 34 + (i // 8) * 460
            y = 196 + (i % 8) * 43
            pygame.draw.rect(canvas, COLORS["green"] if ok else (COLORS["blue"] if i == nxt else COLORS["panel2"]),
                             (x, y, 28, 28), border_radius=4)
            if ok:
                pygame.draw.lines(canvas, COLORS["white"], False, [(x + 6, y + 15), (x + 12, y + 21), (x + 23, y + 7)], 3)
            draw_text(label, x + 40, y, COLORS["grey"] if ok else COLORS["white"], SMALL)
            draw_text(TUTORIAL[i][1], x + 40, y + 22, COLORS["gold"] if i == nxt else COLORS["grey"], TINY)
    else:
        draw_text("UPDATE LOG", 34, 172, COLORS["gold"], FONT)
        LOG_ROWS = 8
        log_top = max(0, min(log_top, len(UPDATE_LOG) - LOG_ROWS))
        button("LOG_LUP", "EARLIER", 28, 200, 110, 28, COLORS["panel2"] if log_top > 0 else (60, 60, 56), TINY)
        for r in range(LOG_ROWS):
            i = log_top + r
            if i >= len(UPDATE_LOG):
                break
            button("LOG_SEL_%d" % i, "v" + UPDATE_LOG[i][0], 28, 230 + r * 31, 110, 28,
                   COLORS["green"] if log_sel == i else COLORS["panel2"], TINY)
        button("LOG_LDN", "LATER", 28, 230 + LOG_ROWS * 31, 110, 28,
               COLORS["panel2"] if log_top + LOG_ROWS < len(UPDATE_LOG) else (60, 60, 56), TINY)
        ver, title, lines = UPDATE_LOG[log_sel]
        draw_text(f"Update {ver}: {title}", 160, 200, COLORS["gold"], SMALL)
        items = []
        for ln in lines:
            ps = wrap_text(ln, 84)
            for k, part in enumerate(ps):
                items.append((("- " if k == 0 else "  ") + part, 22 if k < len(ps) - 1 else 30))
        top = max(0, min(help_scroll, max(0, len(items) - 1)))
        help_scroll = top
        y = 232
        shown = 0
        for (txt, hh) in items[top:]:
            if y + 20 > 540:
                break
            draw_text(txt, 160, y, COLORS["white"], SMALL)
            y += hh
            shown += 1
        more = top + shown < len(items)
        button("HELP_UP", "UP", 880, 154, 56, 30, COLORS["panel2"] if top > 0 else (60, 60, 56), TINY)
        button("HELP_DN", "MORE", 800, 154, 70, 30, COLORS["green"] if more else (60, 60, 56), TINY)
    n = len(HELP_PAGES) + 2
    button("HELP_PREV", "< PREV", 330, 556, 140, 34, COLORS["panel2"], SMALL)
    button("HELP_NEXT", "NEXT >", 490, 556, 140, 34, COLORS["panel2"], SMALL)
    draw_text(f"Page {help_page + 1}/{n}   v{VERSION}", 660, 564, COLORS["grey"], TINY)

def help_button(key):
    global state, help_page, help_prev, log_sel, help_scroll, log_top
    if key == "LOG_LUP":
        log_top = max(0, log_top - 4)
    elif key == "LOG_LDN":
        log_top = min(max(0, len(UPDATE_LOG) - 8), log_top + 4)
    elif key == "NAV_HELP":
        if state != "HELP":
            help_prev = state
            state = "HELP"
    elif key == "HELP_BACK":
        state = help_prev if help_prev not in ("HELP",) else "KINGDOM"
    elif key.startswith("HELP_TAB_"):
        help_page = int(key[9:])
        help_scroll = 0
    elif key == "HELP_NEXT":
        help_page = (help_page + 1) % (len(HELP_PAGES) + 2)
        help_scroll = 0
    elif key == "HELP_PREV":
        help_page = (help_page - 1) % (len(HELP_PAGES) + 2)
        help_scroll = 0
    elif key == "HELP_UP":
        help_scroll = max(0, help_scroll - 6)
    elif key == "HELP_DN":
        help_scroll += 6
    elif key.startswith("LOG_SEL_"):
        log_sel = int(key[8:])
        help_scroll = 0
    elif key == "NAV_LOG":
        help_prev = "MENU"
        help_page = LOG_PAGE
        state = "HELP"
    else:
        return False
    return True

def draw_ping_banner():
    if not pings or state in ("BATTLE", "MENU", "SETTINGS", "MODS", "HELP", "BSET"):
        return
    p = pings[0]
    r = pygame.Rect(560, 582, 390, 17)
    pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 200.0)
    pygame.draw.rect(canvas, (int(150 + 60 * pulse), 40, 36), r, border_radius=6)
    pygame.draw.rect(canvas, COLORS["gold"], r, 2, border_radius=6)
    draw_text(("!! " + p["text"])[:26], r.x + 8, r.y + 1, COLORS["white"], TINY)
    draw_text(f"WATCH {int(p['left'])}s" + (f" +{len(pings) - 1}" if len(pings) > 1 else ""),
              r.x + 270, r.y + 1, (255, 230, 150), TINY)
    buttons["PING_VIEW_" + str(p["id"])] = r

# -------------------- DRAW: MENU / SETTINGS / MODS ----------

confirm_new = False
prev_state = "MENU"

def draw_version_label(x, y):
    # The label is a button: seven quick taps unlock the secret mod menu.
    r = pygame.Rect(x, y, 150, 24)
    buttons["VERSION"] = r
    draw_text(f"Kingdoms at War v{VERSION}", x, y + 4, COLORS["grey"], TINY)

def draw_menu():
    canvas.fill((35, 43, 34))
    draw_text("KINGDOMS AT WAR", 285, 70, COLORS["gold"], TITLE)
    draw_text("BUILD YOUR KINGDOM. EQUIP YOUR ARMY.", 300, 120, COLORS["white"], SMALL)
    y = 160
    if game_started:
        button("M_RESUME", "RESUME", 350, y, 260, 44, COLORS["green"], FONT)
        y += 52
    if newest_slot():
        button("M_CONTINUE", "CONTINUE (LATEST SAVE)", 350, y, 260, 44,
               COLORS["blue"], SMALL)
        y += 52
    label = "TAP AGAIN TO ERASE PROGRESS" if confirm_new else "NEW GAME"
    button("M_NEW", label, 350, y, 260, 44,
           COLORS["red"] if confirm_new else COLORS["panel2"], SMALL)
    y += 52
    if mp["on"]:
        button("MPE_LEAVE", "LEAVE MATCH", 350, y, 260, 44, COLORS["red"], SMALL)
    else:
        button("M_MP", "MULTIPLAYER (LAN)", 350, y, 260, 44, COLORS["blue"], SMALL)
    y += 52
    button("M_SETTINGS", "SETTINGS", 350, y, 260, 44, COLORS["panel2"], SMALL)
    y += 52
    button("NAV_HELP", "HELP & TUTORIAL", 350, y, 260, 44, COLORS["blue"], SMALL)
    y += 52
    button("NAV_LOG", "UPDATE LOG", 350, y, 260, 44, COLORS["panel2"], SMALL)
    y += 52
    button("QUIT", "QUIT", 350, y, 260, 44, COLORS["panel2"], SMALL)
    if mods["modded"]:
        draw_text("This game has been modded.", 370, 560, COLORS["red"], TINY)
    if mp["err"]:
        draw_text(mp["err"][:70], 300, 540, (240, 130, 110), SMALL)
    draw_version_label(20, 570)

def toggle_label(name, on):
    return f"{name}: {'ON' if on else 'OFF'}"

def draw_settings():
    canvas.fill((35, 43, 34))
    draw_text("SETTINGS", 400, 22, COLORS["gold"], TITLE)
    col1, col2 = 60, 500
    button("S_SOUND", toggle_label("SOUND", settings["sound"]), col1, 80, 400, 44,
           COLORS["green"] if settings["sound"] else COLORS["panel2"])
    locked = mods["active"]
    auto_text = "AUTOSAVE: OFF (MOD MENU)" if locked else \
        toggle_label("AUTOSAVE", settings["autosave"])
    button("S_AUTO", auto_text, col1, 134, 400, 44,
           COLORS["grey"] if locked else
           (COLORS["green"] if settings["autosave"] else COLORS["panel2"]))
    button("S_INTERVAL", f"AUTOSAVE EVERY {settings['autosave_interval']} SEC",
           col1, 188, 400, 44)
    button("S_GFX", f"GRAPHICS: {settings['graphics']}", col1, 242, 400, 44)
    button("S_SMOOTH", "SCALING: " + ("SMOOTH" if settings["smooth"] else "FAST"),
           col1, 296, 400, 44)
    button("S_FPS", f"FRAME RATE: {settings['fps']}", col1, 350, 400, 44)
    draw_text("LOW graphics and FAST scaling help older phones.", col1, 404,
              COLORS["grey"], TINY)

    draw_text("SAVES", col2 + 20, 84, COLORS["gold"], SMALL)
    in_battle = battle_in_progress()
    for i, sl in enumerate(SAVE_SLOTS):
        y = 108 + i * 62
        draw_text(f"SLOT {i + 1}", col2 + 4, y + 2, COLORS["white"], TINY)
        draw_text(save_summary(sl), col2 + 4, y + 18, COLORS["grey"], TINY)
        button("S_SAVE_" + sl, "SAVE" if not in_battle else "-", col2 + 220, y, 86, 40,
               COLORS["green"] if game_started and not in_battle else COLORS["grey"], SMALL)
        button("S_LOAD_" + sl, "LOAD", col2 + 314, y, 86, 40, COLORS["blue"], SMALL)
    button("S_LOADAUTO", "LOAD LATEST AUTOSAVE", col2, 300, 400, 40)
    draw_text(save_summary("auto") + "   (3 rolling autosaves)", col2 + 8, 344, COLORS["grey"], TINY)
    button("S_BATTLE", "BATTLE SETTINGS (blood, weather, fx)", col2, 430, 400, 44, COLORS["blue"])
    if mods["unlocked"]:
        button("S_MODS", "MOD MENU", col2, 372, 400, 44, (120, 70, 140))
    button("S_BACK", "BACK", 380, 520, 200, 50, COLORS["panel2"], FONT)
    draw_version_label(20, 570)

def draw_bset():
    canvas.fill((35, 43, 34))
    draw_text("BATTLE SETTINGS", 340, 22, COLORS["gold"], TITLE)
    rows = [("BS_BLOOD", "BLOOD STAYS: " + fade_label(settings["blood_fade"])),
            ("BS_PRINTS", "FOOTPRINTS STAY: " + fade_label(settings["print_fade"])),
            ("BS_DROPS", "DROPPED WEAPONS STAY: " + fade_label(settings["drop_fade"])),
            ("BS_CORPSE", "FALLEN STAY: " + fade_label(settings["corpse_fade"])),
            ("BS_WEATHER", "WEATHER: " + settings["weather"].upper()),
            ("BS_FX", "COMBAT EFFECTS: " + settings["effects"]),
            ("BS_OVER", "FORMATION OVERLAY: " + settings["overlay"]),
            ("BS_VOL", f"SFX VOLUME: {settings['sfx_vol']}%"),
            ("BS_CAP", "UNITS ON FIELD: " + cap_label(settings.get("field_cap", 0)))]
    for i, (k, lab) in enumerate(rows):
        button(k, lab, 60 + (i // 5) * 440, 80 + (i % 5) * 58, 420, 48)
    draw_text("Fade times are in battle seconds. NEVER keeps marks for the whole fight (uses more memory on old phones).", 60, 384, COLORS["grey"], TINY)
    draw_text("Weather AUTO picks by terrain: rain makes mud (slower troops), fog shortens bows, snow slows everyone.", 60, 402, COLORS["grey"], TINY)
    draw_text("Overlay boxes label each squad and show the historical formation chosen by the commanders.", 60, 420, COLORS["grey"], TINY)
    draw_text("Combat effects: parry rings, shield flashes, slashes, falling soldiers. BASIC keeps only simple ones.", 60, 438, COLORS["grey"], TINY)
    draw_text("Units on field: above this limit the rest wait in reserve and arrive as a new wave once half of the current wave has fallen.", 60, 456, COLORS["grey"], TINY)
    button("S_BACK3", "BACK", 380, 520, 200, 50, COLORS["panel2"], FONT)

MOD_BUTTONS = [
    ("MOD_RES", "+1000 RESOURCES"), ("MOD_TECH", "MAX RESEARCH"),
    ("MOD_BUILD", "FINISH CONSTRUCTION"), ("MOD_TROOPS", "+10 SOLDIERS EACH"),
    ("MOD_PROMOTE", "PROMOTE ALL +1 RANK"), ("MOD_CMD", "COMMANDER LEVEL +1"),
    ("MOD_CAPTURE", "CAPTURE SELECTED LAND"), ("MOD_FREE", "FREE COSTS"),
    ("MOD_GOD", "GOD MODE"), ("MOD_WIN", "AUTO-WIN BATTLES"),
]

def draw_mods():
    canvas.fill((40, 32, 46))
    draw_text("MOD MENU", 400, 22, (210, 150, 235), TITLE)
    draw_text("Autosave is off while this menu is active. Saves are flagged modded.",
              190, 68, COLORS["white"], TINY)
    flag = {"MOD_FREE": "free", "MOD_GOD": "god", "MOD_WIN": "win"}
    for i, (key, label) in enumerate(MOD_BUTTONS):
        x = 60 + (i % 2) * 420
        y = 100 + (i // 2) * 62
        if key in flag:
            on = mods[flag[key]]
            button(key, f"{label}: {'ON' if on else 'OFF'}", x, y, 400, 50,
                   COLORS["green"] if on else COLORS["panel2"])
        else:
            button(key, label, x, y, 400, 50)
    button("MOD_OFF", "DEACTIVATE AND LOCK", 250, 440, 220, 50, COLORS["red"])
    button("S_BACK2", "BACK", 500, 440, 200, 50, COLORS["panel2"], FONT)
    draw_text(f"Selected land: {selected_tile[0]+1}-{selected_tile[1]+1}", 60, 520,
              COLORS["grey"], TINY)

def menu_button(key):
    if key in ("M_NEW", "M_CONTINUE") and mp["on"]:
        mp_leave_quiet()
    # Returns True when the key belonged to the menu system.
    global state, game_started, confirm_new, prev_state
    if key == "M_RESUME":
        state = "KINGDOM"
    elif key == "M_CONTINUE":
        slot = newest_slot()
        if slot:
            load_game(slot)
    elif key == "M_NEW":
        if game_started and not confirm_new:
            confirm_new = True
            return True
        new_game()
    elif key == "M_SETTINGS":
        prev_state = state
        state = "SETTINGS"
    elif key == "NAV_MENU":
        confirm_new = False
        if game_started:
            if autosave_ok():
                save_game("auto", True)
        state = "MENU"
    elif key == "S_BACK":
        save_settings()
        state = prev_state if prev_state != "SETTINGS" else "MENU"
    elif key == "S_SOUND":
        settings["sound"] = not settings["sound"]
    elif key == "S_AUTO":
        if mods["active"]:
            notify("Autosave is locked off while the mod menu is active.")
        else:
            settings["autosave"] = not settings["autosave"]
    elif key == "S_INTERVAL":
        opts = [30, 60, 120, 300]
        i = opts.index(settings["autosave_interval"]) if \
            settings["autosave_interval"] in opts else 0
        settings["autosave_interval"] = opts[(i + 1) % len(opts)]
    elif key == "S_GFX":
        settings["graphics"] = {"LOW": "MEDIUM", "MEDIUM": "HIGH"}.get(settings["graphics"], "LOW")
    elif key == "S_SMOOTH":
        settings["smooth"] = not settings["smooth"]
    elif key == "S_FPS":
        opts = [30, 45, 60]
        settings["fps"] = opts[(opts.index(settings["fps"]) + 1) % 3]
    elif key.startswith("S_SAVE_"):
        if game_started:
            save_game(key[-2:])
        else:
            notify("Start a game first.")
    elif key.startswith("S_LOAD_"):
        load_game(key[-2:])
    elif key == "S_LOADAUTO":
        load_game("auto")
    elif key == "S_MODS":
        if mods["unlocked"]:
            activate_mods()
            state = "MODS"
    elif key == "S_BATTLE":
        state = "BSET"
    elif key == "S_BACK3":
        save_settings()
        state = "SETTINGS"
    elif key in ("BS_BLOOD", "BS_PRINTS", "BS_DROPS", "BS_CORPSE"):
        k = {"BS_BLOOD": "blood_fade", "BS_PRINTS": "print_fade", "BS_DROPS": "drop_fade", "BS_CORPSE": "corpse_fade"}[key]
        settings[k] = cycle_opt(FADE_OPTS, settings[k])
    elif key == "BS_WEATHER":
        settings["weather"] = cycle_opt(WEATHER_OPTS, settings["weather"])
    elif key == "BS_FX":
        settings["effects"] = cycle_opt(EFFECT_OPTS, settings["effects"])
    elif key == "BS_OVER":
        settings["overlay"] = cycle_opt(OVERLAY_OPTS, settings["overlay"])
    elif key == "BS_CAP":
        settings["field_cap"] = cycle_opt(FIELD_CAPS, settings.get("field_cap", 0))
    elif key == "BS_VOL":
        settings["sfx_vol"] = cycle_opt([0, 25, 50, 75, 100], settings["sfx_vol"])
        play_sound("block", 0.8)
    elif key == "S_BACK2":
        state = "SETTINGS"
    elif key == "MOD_OFF":
        deactivate_mods()
        state = "SETTINGS"
    elif key == "VERSION":
        tap_version()
    elif key.startswith("MOD_") and mods["active"]:
        mod_action(key)
    else:
        return False
    return True

# -------------------- 0.6.1: COMMANDER EDITOR AND MERCENARY COMPANIES ----------------

CMD_SKIN_NAMES = ["Fair", "Light", "Tan", "Brown", "Dark"]
DEFAULT_CMD_LOOK = {"skin": 1, "hair": 4, "style": 1, "beard": True, "sex": "M", "build": "average"}
STYLES_M = [0, 1, 2]
STYLES_F = [1, 2, 3, 4]
STYLE_NAMES = {0: "Bald", 1: "Short", 2: "Long", 3: "Ponytail", 4: "Braid"}

def cmd_look():
    lk = commander.get("look")
    if not isinstance(lk, dict):
        lk = dict(DEFAULT_CMD_LOOK)
        commander["look"] = lk
    for k, v in DEFAULT_CMD_LOOK.items():
        lk.setdefault(k, v)
    return lk

def cmd_color():
    # The cloak the commander wears (None = the army blue).
    return shirt_rgb(commander.get("color", 0))

def cmd_titles():
    return CMD_TITLE_F if cmd_look()["sex"] == "F" else CMD_TITLE

def cmd_name_parts():
    words = str(commander.get("name", "Lord Aldric")).split()
    title = words[0] if words and words[0] in CMD_TITLE + CMD_TITLE_F else cmd_titles()[0]
    first = " ".join(words[1:] if words and words[0] in CMD_TITLE + CMD_TITLE_F else words) or "Aldric"
    return title, first

def cmd_set_name(title, first):
    commander["name"] = (title + " " + first).strip()

def cmd_names():
    return FEMALE_FIRST if cmd_look()["sex"] == "F" else MALE_FIRST

def cmd_edit_button(key):
    global state
    lk = cmd_look()
    if key == "CE_OPEN":
        state = "CMDEDIT"
    elif key == "CE_DONE":
        state = "ARMY"
    elif key in ("CE_SEX_M", "CE_SEX_F"):
        want = key[-1]
        if lk["sex"] != want:
            lk["sex"] = want
            if want == "F":
                lk["beard"] = False
                if lk["style"] not in STYLES_F:
                    lk["style"] = 3
                if lk["build"] == "broad":
                    lk["build"] = "average"
            else:
                if lk["style"] not in STYLES_M:
                    lk["style"] = 1
            title, first = cmd_name_parts()
            names = cmd_names()
            cmd_set_name(cmd_titles()[0] if title not in cmd_titles() else title,
                         first if first in names else names[0])
    elif key.startswith("CE_SKIN_"):
        lk["skin"] = int(key[8:])
    elif key.startswith("CE_HAIR_"):
        lk["hair"] = int(key[8:])
    elif key in ("CE_STYLE_N", "CE_STYLE_P"):
        opts = STYLES_F if lk["sex"] == "F" else STYLES_M
        i = opts.index(lk["style"]) if lk["style"] in opts else 0
        lk["style"] = opts[(i + (1 if key.endswith("N") else -1)) % len(opts)]
    elif key == "CE_BEARD":
        if lk["sex"] != "F":
            lk["beard"] = not lk["beard"]
    elif key == "CE_BUILD":
        opts = ["lean", "average"] if lk["sex"] == "F" else ["lean", "average", "broad"]
        i = opts.index(lk["build"]) if lk["build"] in opts else 1
        lk["build"] = opts[(i + 1) % len(opts)]
    elif key.startswith("CE_COL_"):
        commander["color"] = int(key[7:])
    elif key in ("CE_NAME_N", "CE_NAME_P"):
        title, first = cmd_name_parts()
        names = cmd_names()
        i = names.index(first) if first in names else 0
        cmd_set_name(title, names[(i + (1 if key.endswith("N") else -1)) % len(names)])
    elif key == "CE_TITLE":
        title, first = cmd_name_parts()
        ts = cmd_titles()
        i = ts.index(title) if title in ts else 0
        cmd_set_name(ts[(i + 1) % len(ts)], first)
    else:
        return False
    return True

def draw_cmd_edit():
    canvas.fill((44, 46, 40))
    lk = cmd_look()
    draw_text("YOUR COMMANDER", 24, 14, COLORS["gold"], FONT)
    button("CE_DONE", "DONE", 850, 8, 96, 34, COLORS["green"], SMALL)
    panel((14, 56, 270, 530))
    col = cmd_color() or COLORS["player"]
    draw_portrait(149, 170, 54, lk, "Commander", 8, col)
    draw_text(commander["name"], 30, 360, COLORS["gold"], SMALL)
    draw_text("Level %d  %s tactics" % (commander["level"], tactics_label(player_tactics())), 30, 388, COLORS["white"], TINY)
    draw_text("Your look shows in the Army tab, the", 30, 430, COLORS["grey"], TINY)
    draw_text("settlement and on the battlefield.", 30, 448, COLORS["grey"], TINY)
    panel((296, 56, 650, 530))
    x0 = 430
    draw_text("GENDER", 312, 76, COLORS["white"], SMALL)
    button("CE_SEX_M", "MALE", x0, 70, 110, 34, COLORS["green"] if lk["sex"] == "M" else COLORS["panel2"], SMALL)
    button("CE_SEX_F", "FEMALE", x0 + 120, 70, 110, 34, COLORS["green"] if lk["sex"] == "F" else COLORS["panel2"], SMALL)
    draw_text("SKIN", 312, 124, COLORS["white"], SMALL)
    for i, c in enumerate(SKIN_TONES):
        button("CE_SKIN_%d" % i, "", x0 + i * 50, 118, 44, 34, c)
        if lk["skin"] == i:
            pygame.draw.rect(canvas, COLORS["white"], (x0 + i * 50 - 2, 116, 48, 38), 3, border_radius=6)
    draw_text("HAIR COLOUR", 312, 172, COLORS["white"], SMALL)
    for i, c in enumerate(HAIR_TONES):
        button("CE_HAIR_%d" % i, "", x0 + i * 50, 166, 44, 34, c)
        if lk["hair"] == i:
            pygame.draw.rect(canvas, COLORS["white"], (x0 + i * 50 - 2, 164, 48, 38), 3, border_radius=6)
    draw_text("HAIR STYLE", 312, 220, COLORS["white"], SMALL)
    button("CE_STYLE_P", "<", x0, 214, 50, 34, COLORS["panel2"], SMALL)
    draw_text(STYLE_NAMES.get(lk["style"], "Short"), x0 + 68, 222, COLORS["gold"], SMALL)
    button("CE_STYLE_N", ">", x0 + 190, 214, 50, 34, COLORS["panel2"], SMALL)
    draw_text("BEARD", 312, 268, COLORS["white"], SMALL)
    if lk["sex"] == "F":
        draw_text("-", x0 + 10, 268, COLORS["grey"], SMALL)
    else:
        button("CE_BEARD", "ON" if lk["beard"] else "OFF", x0, 262, 110, 34,
               COLORS["green"] if lk["beard"] else COLORS["panel2"], SMALL)
    draw_text("BUILD", 312, 316, COLORS["white"], SMALL)
    button("CE_BUILD", lk["build"].upper(), x0, 310, 140, 34, COLORS["panel2"], SMALL)
    draw_text("CLOAK", 312, 364, COLORS["white"], SMALL)
    cur = int(commander.get("color", 0))
    for i, (nm, rgb) in enumerate(SHIRT_COLORS):
        x = x0 + (i % 7) * 50
        y = 358 + (i // 7) * 40
        button("CE_COL_%d" % i, "" if rgb else "Std", x, y, 44, 34, rgb or COLORS["player"], TINY)
        if cur == i:
            pygame.draw.rect(canvas, COLORS["white"], (x - 2, y - 2, 48, 38), 3, border_radius=6)
    draw_text("Cloak: " + SHIRT_COLORS[cur][0], x0, 440, COLORS["grey"], TINY)
    draw_text("NAME", 312, 478, COLORS["white"], SMALL)
    title, first = cmd_name_parts()
    button("CE_NAME_P", "<", x0, 472, 50, 34, COLORS["panel2"], SMALL)
    draw_text(first, x0 + 64, 480, COLORS["gold"], SMALL)
    button("CE_NAME_N", ">", x0 + 190, 472, 50, 34, COLORS["panel2"], SMALL)
    button("CE_TITLE", title.upper(), x0 + 260, 472, 130, 34, COLORS["panel2"], SMALL)

# ------------------------------- MERCENARY COMPANIES -------------------------------

MERC_NAMES = ["Black Boar Company", "Free Lances of Varn", "The Iron Oath", "Redcloak Pikes",
              "Ash Wolves", "The Gilded Bows", "Crimson Standard", "Hollow Crown Riders",
              "Stormcrow Band", "Thornwall Company", "Pale Rose Guard", "Grey Hawk Sellswords"]
MERC_TINT = (126, 52, 52)
mercs = {"offers": [], "next": 1, "offer_year": 0, "bands": []}
merc_confirm = [None]

def merc_reset():
    mercs.clear()
    mercs.update({"offers": [], "next": 1, "offer_year": 0, "bands": []})

def merc_band(bid):
    for b in mercs["bands"]:
        if b["id"] == bid:
            return b
    return None

def merc_members(bid):
    return [s for s in roster if s.get("mb") == bid]

def merc_offer_make():
    kind = random.choice(["Infantry", "Infantry", "Spearmen", "Archers", "Cavalry"])
    n = int(clamp(random.randint(6, 12) + (year - 1) // 3, 6, 30))
    rank = int(clamp(random.choice([3, 3, 4, 4, 5]) + (1 if year > 8 else 0), 3, 6))
    price = n * (25 + 15 * rank) * (2 if kind == "Cavalry" else 1)
    o = {"id": mercs["next"], "name": random.choice(MERC_NAMES), "kind": kind, "n": n, "rank": rank,
         "loyalty": random.randint(20, 55), "years": random.randint(1, 3), "price": price,
         "wage": int(price * 0.25)}
    mercs["next"] += 1
    return o

def merc_refresh_offers(force=False):
    if force or not mercs["offers"] or mercs["offer_year"] != year:
        mercs["offers"] = [merc_offer_make() for _ in range(3)]
        mercs["offer_year"] = year

def merc_hire(oid):
    o = next((x for x in mercs["offers"] if x["id"] == oid), None)
    if not o:
        return
    if resources["Gold"] < o["price"] and not mods["free"]:
        notify("Need %d gold to hire %s." % (o["price"], o["name"]))
        return
    if capacity_left() < o["n"]:
        notify("Barracks room for %d more soldiers is needed." % o["n"])
        return
    if not mods["free"]:
        resources["Gold"] -= o["price"]
    bid = o["id"]
    band = {"id": bid, "name": o["name"], "kind": o["kind"], "n": o["n"], "rank": o["rank"],
            "loyalty": o["loyalty"], "start": year, "until": year + o["years"], "wage": o["wage"],
            "price": o["price"]}
    mercs["bands"].append(band)
    mercs["offers"] = [x for x in mercs["offers"] if x["id"] != oid]
    ranks[o["kind"]][o["rank"]] += o["n"]
    global ROSTER_READY
    for _ in range(o["n"]):
        s = new_soldier(o["kind"], o["rank"])
        s["mb"] = bid
        s["mloy"] = band["loyalty"]
        s["mkit"] = enemy_kit(26 + 4 * o["rank"], o["kind"])
        roster.append(s)
    ROSTER_READY = True
    sync_army()
    notify("%s (%d %s) have signed on for %d years." % (o["name"], o["n"], o["kind"], o["years"]), 5.0)

def merc_set_loyalty(band, v):
    band["loyalty"] = int(clamp(v, 0, 100))
    for s in merc_members(band["id"]):
        s["mloy"] = band["loyalty"]

def merc_remove_members(band, ids=None):
    gone = [s for s in merc_members(band["id"]) if ids is None or s["id"] in ids]
    for s in gone:
        ranks[s["kind"]][s["rank"]] = max(0, ranks[s["kind"]][s["rank"]] - 1)
    gid = set(s["id"] for s in gone)
    roster[:] = [s for s in roster if s["id"] not in gid]
    sync_army()
    return len(gone)

def merc_year():
    # Called at every new year: wages, loyalty drift, desertion, contracts ending.
    for band in mercs["bands"][:]:
        if not merc_members(band["id"]):
            mercs["bands"].remove(band)
            continue
        if year >= band["until"]:
            n = merc_remove_members(band)
            mercs["bands"].remove(band)
            notify("%s's contract has ended: %d mercenaries leave with their gear." % (band["name"], n), 6.0)
            continue
        if mods["free"] or resources["Gold"] >= band["wage"]:
            if not mods["free"]:
                resources["Gold"] -= band["wage"]
            merc_set_loyalty(band, band["loyalty"] - 4)
        else:
            merc_set_loyalty(band, band["loyalty"] - 30)
            notify("You could not pay %s: their loyalty drops." % band["name"], 5.0)
        if band["loyalty"] < 35:
            risk = (35 - band["loyalty"]) / 100.0 * 0.8
            leavers = set(s["id"] for s in merc_members(band["id"]) if random.random() < risk)
            if band["loyalty"] <= 0:
                leavers = set(s["id"] for s in merc_members(band["id"]))
            if leavers:
                n = merc_remove_members(band, leavers)
                notify("%d of %s deserted (low loyalty)." % (n, band["name"]), 5.0)
    merc_refresh_offers()

def merc_after_battle(victory):
    for band in mercs["bands"]:
        merc_set_loyalty(band, band["loyalty"] + (3 if victory else -6))

def merc_button(key):
    if not key.startswith("MERC_"):
        return False
    if key == "MERC_REFRESH":
        if resources["Gold"] >= 60 or mods["free"]:
            if not mods["free"]:
                resources["Gold"] -= 60
            merc_refresh_offers(True)
        else:
            notify("Finding new companies costs 60 gold.")
        return True
    kind, _, rest = key[5:].partition("_")
    bid = int(rest) if rest.isdigit() else -1
    if kind == "HIRE":
        merc_hire(bid)
    elif kind == "BONUS":
        b = merc_band(bid)
        cost = b["n"] * 20 if b else 0
        if b and (resources["Gold"] >= cost or mods["free"]):
            if not mods["free"]:
                resources["Gold"] -= cost
            merc_set_loyalty(b, b["loyalty"] + 20)
            notify("%s are pleased with the bonus." % b["name"])
        elif b:
            notify("A bonus costs %d gold." % cost)
    elif kind == "RENEW":
        b = merc_band(bid)
        cost = int(b["price"] * 0.4) if b else 0
        if b and b["until"] - year > 1:
            notify("You can renew in the last year of the contract.")
        elif b and (resources["Gold"] >= cost or mods["free"]):
            if not mods["free"]:
                resources["Gold"] -= cost
            b["until"] += 2
            merc_set_loyalty(b, b["loyalty"] + 10)
            notify("%s renew for 2 more years." % b["name"])
        elif b:
            notify("Renewing costs %d gold." % cost)
    elif kind == "RELEASE":
        b = merc_band(bid)
        if b:
            if merc_confirm[0] != bid:
                merc_confirm[0] = bid
                notify("Tap RELEASE again to send %s away (no refund)." % b["name"])
            else:
                merc_confirm[0] = None
                n = merc_remove_members(b)
                mercs["bands"].remove(b)
                notify("%d mercenaries released." % n)
    return True

def draw_mercs_tab():
    merc_refresh_offers()
    panel((14, 110, 466, 478))
    draw_text("COMPANIES FOR HIRE", 28, 118, COLORS["gold"], SMALL)
    button("MERC_REFRESH", "NEW OFFERS 60g", 316, 114, 150, 28, COLORS["panel2"], TINY)
    for i, o in enumerate(mercs["offers"][:3]):
        y = 150 + i * 144
        pygame.draw.rect(canvas, COLORS["panel2"], (24, y, 446, 136), border_radius=6)
        draw_text(o["name"], 36, y + 6, COLORS["white"], SMALL)
        draw_text("%d %s, rank %d, well armed" % (o["n"], o["kind"], o["rank"]), 36, y + 34, COLORS["white"], TINY)
        lc = (200, 90, 80) if o["loyalty"] < 35 else COLORS["gold"]
        draw_text("Loyalty %d%%   Contract %d years" % (o["loyalty"], o["years"]), 36, y + 54, lc, TINY)
        draw_text("Hire %d gold, wages %d gold a year" % (o["price"], o["wage"]), 36, y + 74, COLORS["white"], TINY)
        ok = resources["Gold"] >= o["price"] and capacity_left() >= o["n"]
        draw_text("Needs %d free barracks places" % o["n"], 36, y + 94, COLORS["grey"], TINY)
        button("MERC_HIRE_%d" % o["id"], "HIRE", 350, y + 84, 110, 40, COLORS["green"] if ok else (70, 70, 64), SMALL)
    panel((490, 110, 456, 478))
    draw_text("YOUR MERCENARIES", 504, 118, COLORS["gold"], SMALL)
    if not mercs["bands"]:
        for i, ln in enumerate(wrap_text("Sellswords are strong and well armed but not loyal. They wait for their pay, "
                                         "leave when the contract ends and may desert if loyalty falls under 35%. "
                                         "Win battles and pay bonuses to keep them.", 50)):
            draw_text(ln, 504, 150 + i * 18, COLORS["white"], TINY)
    for i, b in enumerate(mercs["bands"][:3]):
        y = 146 + i * 144
        pygame.draw.rect(canvas, COLORS["panel2"], (500, y, 436, 136), border_radius=6)
        alive = len(merc_members(b["id"]))
        draw_text("%s  %d/%d" % (b["name"], alive, b["n"]), 512, y + 6, COLORS["white"], SMALL)
        left = max(0.0, b["until"] - year - year_timer / 60.0)
        draw_text("%s, contract left %.1f years, wages %d/yr" % (b["kind"], left, b["wage"]), 512, y + 32, COLORS["grey"], TINY)
        bar(512, y + 58, 200, b["loyalty"] / 100.0, (200, 90, 80) if b["loyalty"] < 35 else COLORS["green"],
            "Loyalty %d%%" % b["loyalty"])
        button("MERC_BONUS_%d" % b["id"], "BONUS %dg" % (b["n"] * 20), 512, y + 86, 120, 38, COLORS["panel"], TINY)
        button("MERC_RENEW_%d" % b["id"], "RENEW", 640, y + 86, 130, 38, COLORS["green"] if b["until"] - year <= 1 else (70, 70, 64), TINY)
        button("MERC_RELEASE_%d" % b["id"], "SURE?" if merc_confirm[0] == b["id"] else "RELEASE", 778, y + 86, 148, 38, COLORS["red"], TINY)

# -------------------- 0.6.2: QRF (quick reaction force) ----------------

qrf_note = [""]

def qrf_ids():
    return [s["id"] for s in roster if s["duty"] == "qrf" and s["inj"] < 70]

def qrf_route(tx, ty):
    # Road from the home base to the fight over lands you hold and that are not blockaded.
    # Returns (path, blocked_names): path is None when no clear road exists.
    def bfs(ignore_blockade):
        prev = {CAPITAL: None}
        queue = [CAPITAL]
        qi = 0
        while qi < len(queue):
            cur = queue[qi]
            qi += 1
            if cur == (tx, ty):
                path = []
                while cur is not None:
                    path.append(list(cur))
                    cur = prev[cur]
                path.reverse()
                return path
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = cur[0] + dx, cur[1] + dy
                if not (0 <= nx < MAP_W and 0 <= ny < MAP_H) or (nx, ny) in prev:
                    continue
                t = territories[ny][nx]
                if (nx, ny) == (tx, ty) or (t["owner"] == 1 and (ignore_blockade or t["raid"] <= 0)):
                    prev[(nx, ny)] = cur
                    queue.append((nx, ny))
        return None
    clear = bfs(False)
    if clear is not None:
        return clear, []
    open_road = bfs(True)
    if open_road is None:
        return None, []
    return None, [territories[p[1]][p[0]]["name"] for p in open_road
                  if territories[p[1]][p[0]]["raid"] > 0 and (p[0], p[1]) != (tx, ty)]

def qrf_dispatch(b, req):
    # Called when backup is requested: the QRF is assembled at the home base and marches to the fight.
    if b.get("no_backup") or any(p.get("qrf") for p in b.get("backup", [])):
        return False
    inuse = battle_ids_in_use()
    ids = [i for i in qrf_ids() if i not in inuse]
    if len(ids) < 3:
        return False
    tx, ty = b["target"]
    path, blocked = qrf_route(tx, ty)
    if path is None:
        if blocked:
            where = blocked[0]
            qrf_note[0] = "QRF cannot march: the road is blockaded at %s." % where
            if b.get("qrf_warn") != where:
                b["qrf_warn"] = where
                b["log"].append((b["t"], "QRF is held at home: blockade at %s." % where))
                del b["log"][:-6]
        else:
            qrf_note[0] = "QRF has no road to this land."
        return False
    eta = clamp(4.0 + 2.0 * (len(path) - 1), 4.0, 45.0)
    b.setdefault("backup", []).append({"legion": -1, "tag": "Q", "name": "QRF", "ids": ids, "left": eta, "eta": eta,
                                       "arrived": False, "qrf": True, "cmd_name": "QRF Captain", "path": path})
    b.setdefault("backup_ids", set()).update(ids)
    qrf_note[0] = "QRF marching to %s, ETA %ds." % (b["name"], int(eta))
    b["log"].append((b["t"], "QRF assembled at home: %d soldiers march %d lands, ETA %ds" % (len(ids), len(path) - 1, int(eta))))
    b["join_banner"] = ("PING: QRF marches from home, ETA %ds" % int(eta), b["t"])
    del b["log"][:-6]
    if not b.get("headless") and not mute_sim:
        play_sound("horn_backup", 0.7)
        notify("PING: the QRF is marching from home (%ds)." % int(eta), 3.5)
    return True

def qrf_check_blockades(b, p, dt):
    # A blockade that closes the road holds the column up.
    if not p.get("qrf") or p["arrived"]:
        return
    for pos in p.get("path", [])[1:-1]:
        t = territories[pos[1]][pos[0]]
        if t["owner"] == 1 and t["raid"] > 0:
            p["left"] += dt
            if not p.get("held"):
                p["held"] = True
                b["log"].append((b["t"], "QRF is held up by the blockade at %s." % t["name"]))
                del b["log"][:-6]
            return
    p["held"] = False

def qrf_button(key):
    if key.startswith("QRF_ADD_"):
        assign_duty("qrf", 5, "qrf", key[8:])
    elif key.startswith("QRF_REM_"):
        kind = key[8:]
        for s in [s for s in roster if s["duty"] == "qrf" and s["kind"] == kind][:5]:
            s["duty"] = "reserve"
    elif key == "QRF_DISBAND":
        release_duty("qrf")
    elif key == "DT_QRF":
        open_numpad("SOLDIERS TO KEEP IN THE QRF", "duty", "qrf", duty_targets.get("qrf", 0), 200)
    else:
        return False
    return True

def draw_qrf_tab():
    panel((14, 110, 466, 478))
    draw_text("QUICK REACTION FORCE", 28, 118, COLORS["gold"], SMALL)
    ids = duty_ids("qrf")
    inuse = battle_ids_in_use()
    away_n = sum(1 for i in ids if i in inuse)
    draw_text("Soldiers %d   Strength %d   On the march or fighting %d" % (len(ids), int(force_value(ids)) if ids else 0, away_n),
              28, 148, COLORS["white"], TINY)
    for i, kind in enumerate(UNIT_ORDER):
        y = 176 + i * 44
        n = sum(1 for sid in ids if by_id(sid) and by_id(sid)["kind"] == kind)
        pygame.draw.rect(canvas, COLORS["panel2"], (24, y, 446, 38), border_radius=5)
        draw_text("%s: %d" % (kind, n), 36, y + 10, COLORS["white"], SMALL)
        button("QRF_REM_" + kind, "-5", 270, y + 4, 90, 30, f=TINY)
        button("QRF_ADD_" + kind, "+5", 370, y + 4, 90, 30, COLORS["green"], TINY)
    button("QRF_DISBAND", "DISBAND", 28, 362, 110, 34, (130, 60, 50), TINY)
    button("DT_QRF", duty_target_text("qrf") + (" soldiers" if "qrf" in duty_targets else ""), 148, 362, 190, 34,
           COLORS["blue"] if "qrf" in duty_targets else COLORS["panel2"], TINY)
    draw_text("Reserve available: %d" % reserve_count(), 28, 408, COLORS["gold"], TINY)
    if qrf_note[0]:
        draw_text(qrf_note[0][:60], 28, 430, (230, 170, 90), TINY)
    panel((490, 110, 456, 478))
    draw_text("HOW IT WORKS", 504, 118, COLORS["gold"], SMALL)
    lines = ["The QRF waits at your home base. Pick how many infantry, spearmen, archers and cavalry it holds, "
             "like a legion.",
             "When your commander calls for backup (outnumbered, a squad breaking, or half the army unable to fight) "
             "the QRF is assembled and marches from home to the fight.",
             "March time grows with the distance: about 8 seconds plus 4 seconds for every land on the road.",
             "The road must run over your own lands. A blockade on the road holds the QRF up, or keeps it at home "
             "when there is no other road. Break the blockade to free it.",
             "Soldiers in the QRF are not in the reserve, so they will not join your own conquests. With a Command "
             "Post, KEEP refills the QRF from the reserve."]
    y = 150
    for ln in lines:
        for part in wrap_text(ln, 50):
            draw_text(part, 504, y, COLORS["white"], TINY)
            y += 16
        y += 8

# -------------------- 0.7.3: AI KINGDOMS THAT PLAY BY THE PLAYER'S RULES --------------------
# Every AI house now has a treasury, food and arms stock, upkeep, a recruitment queue, research, a standing
# army that its attacks really spend, supply convoys with escorts that can be ambushed, war weariness and a
# ruler.  It negotiates with you (peace, truce, alliance, marriage, trade pact, vassalage), can betray you,
# and its ruler can die and be succeeded.  Everything is a handful of numbers per house, ticked every 5 s.

AI_NAMES = ("Red March", "Black Reach")
AI_TRAITS = ("Warlike", "Prudent", "Greedy", "Honourable", "Treacherous")
AI_TRAIT_TXT = {"Warlike": "eager for conquest", "Prudent": "cautious", "Greedy": "covets gold",
                "Honourable": "keeps its word", "Treacherous": "cannot be trusted"}
AI_M = ["Aldous", "Borin", "Cedric", "Doran", "Edmund", "Fenwick", "Garrick", "Hadrian", "Ivor", "Joren"]
AI_F = ["Aveline", "Brenna", "Cordelia", "Delphine", "Elowen", "Freya", "Gwendolyn", "Isolde", "Maren", "Rowena"]
AI_COST = {"Infantry": (12, 6, 2, 6.0), "Spearmen": (10, 5, 3, 6.0),
           "Archers": (14, 6, 2, 8.0), "Cavalry": (38, 14, 6, 14.0)}      # gold, food, arms, training seconds
AI_STANCE_COL = {"war": (220, 90, 70), "truce": (225, 190, 90), "peace": (110, 190, 120),
                 "alliance": (90, 170, 240), "vassal": (190, 140, 230)}

ai_h = {}
ai_cv = []
ai_props = []
ai_log_l = []
ai_clock = {"econ": 0.0, "cv": 0.0, "dip": 0.0, "year": 0.0, "id": 1}
ai_war = {"on": True, "until": 0.0}            # the two houses fight each other unless a truce holds
ai_sel = {"scroll": 0}

def ai_elapsed():
    return (year - 1) * 60.0 + year_timer

def ai_say(text, announce=False):
    ai_log_l.append(text)
    del ai_log_l[:-12]
    if announce:
        log_event(text, True)

def ai_tiles(name):
    return [(x, y) for y in range(MAP_H) for x in range(MAP_W)
            if territories[y][x]["owner"] == 2 and territories[y][x].get("house") == name]

def ai_new_ruler(old=None):
    female = random.random() < 0.4
    r = {"name": random.choice(AI_F if female else AI_M), "female": female,
         "age": random.randint(24, 52), "trait": random.choice(AI_TRAITS)}
    if old and random.random() < 0.4:
        r["trait"] = old["trait"]
        r["age"] = random.randint(18, 34)
    return r

def ai_new_house(name):
    tl = ai_tiles(name)
    ss = sum(territories[y][x]["strength"] for x, y in tl)
    h = {"name": name, "gold": 260.0 + 50 * len(tl), "food": 220.0, "arms": 90.0, "tech": 1.0, "rp": 0.0,
         "army": {"Infantry": 0, "Spearmen": 0, "Archers": 0, "Cavalry": 0}, "queue": [],
         "ruler": ai_new_ruler(), "rel": -20.0, "stance": "war", "since": 0.0, "truce_until": 0.0,
         "marriage": None, "trade": False, "weary": 0.0, "plan": None, "cool": 40.0, "tiles_n": len(tl),
         "gift_t": 0.0, "force_attack": False, "ally_war": False, "income": 0.0, "dead": False}
    n0 = int(ss * 0.55) + 6
    for k, f in zip(UNIT_ORDER, (0.45, 0.20, 0.25, 0.10)):
        h["army"][k] = int(n0 * f)
    return h

def ai_ensure():
    for nm in AI_NAMES:
        if nm not in ai_h:
            ai_h[nm] = ai_new_house(nm)

def ai_reset():
    ai_h.clear()
    del ai_cv[:]
    del ai_props[:]
    del ai_log_l[:]
    ai_clock.update({"econ": 0.0, "cv": 0.0, "dip": 0.0, "year": 0.0, "id": 1})
    ai_war.update({"on": True, "until": 0.0})

def ai_n(h):
    return sum(h["army"].values())

def ai_quality(h):
    return 1.0 + 0.05 * int(h["tech"])

def ai_morale(h):
    return clamp(1.0 - h["weary"] / 250.0, 0.6, 1.0)

def ai_power(h, counts=None):
    c = counts if counts is not None else h["army"]
    w = {"Infantry": 1.0, "Spearmen": 0.95, "Archers": 0.9, "Cavalry": 1.5}
    return sum(c.get(k, 0) * w[k] for k in w) * ai_quality(h) * ai_morale(h)

def ai_player_power():
    leg = 0
    for L in legions:
        try:
            leg += len(duty_ids("leg:%d" % L["id"])) * 0.2
        except Exception:
            pass
    return army_total() * (1.0 + 0.06 * tech_tier) + leg

def ai_grow():
    owned = sum(1 for row in territories for t in row if t["owner"] == 1)
    return min(4.0, 1.0 + 0.07 * max(0, owned - 1) + 0.04 * max(0, year - 1))

def ai_strength_for(n):
    return int(clamp(math.ceil(n / (0.7 * ai_grow())), 8, 90))

# ---- economy

def ai_income(h, tl):
    g = f = a = 0.0
    for (x, y) in tl:
        t = territories[y][x]
        tr = t.get("terrain", "plains")
        g += 0.8 + (0.15 if tr == "plains" else 0.0) + 0.006 * t["strength"]
        f += 0.55 + (0.2 if tr == "plains" else -0.15 if tr == "marsh" else 0.0)
        a += 0.14 + (0.16 if tr == "hills" else 0.0) + (0.2 if t.get("res") == "Iron Ore" else 0.05 if t.get("res") == "Stone" else 0.0)
    if h["trade"]:
        g *= 1.10
    return g, f, a

def ai_mix(h):
    mix = {"Infantry": 0.45, "Spearmen": 0.20, "Archers": 0.25, "Cavalry": 0.10}
    tr = h["ruler"]["trait"]
    if tr == "Warlike":
        mix["Cavalry"] += 0.05
        mix["Archers"] -= 0.05
    tot = max(1, army_total())
    if army.get("Cavalry", 0) / tot > 0.22:
        mix["Spearmen"] += 0.12
        mix["Cavalry"] -= 0.06
        mix["Infantry"] -= 0.06
    if army.get("Archers", 0) / tot > 0.35:
        mix["Cavalry"] += 0.06
        mix["Archers"] -= 0.06
    for k in mix:
        mix[k] = max(0.08, mix[k])          # old ways never die: cheap spear and infantry stay in every army
    s = sum(mix.values())
    return {k: v / s for k, v in mix.items()}

def ai_cost(h, kind):
    g, f, a, tt = AI_COST[kind]
    q = 1.0 + 0.12 * int(h["tech"])
    return g * q, f, a * (1.0 + 0.15 * int(h["tech"])), tt

def ai_target_size(h, nt):
    at_war = h["stance"] in ("war",) or ai_war["on"]
    base = int((14 * nt + 10) * (1.25 if at_war else 1.0))
    if h["stance"] == "war":
        base = max(base, int(0.6 * ai_player_power()))      # an enemy keeps pace with you, within its means
    return min(base, 40 * nt)

def ai_econ(h, dt):
    tl = ai_tiles(h["name"])
    nt = len(tl)
    if nt != h["tiles_n"]:
        if nt < h["tiles_n"]:                           # a land was lost: the garrison falls with it
            lost = h["tiles_n"] - nt
            for k in h["army"]:
                h["army"][k] = int(h["army"][k] * (1.0 - 0.12 * lost))
            h["weary"] = min(100.0, h["weary"] + 10.0 * lost)
        h["tiles_n"] = nt
    if nt == 0:
        h["dead"] = True
        return
    h["dead"] = False
    g, f, a = ai_income(h, tl)
    n = ai_n(h)
    up_g, up_f = 0.022 * n, 0.020 * n
    h["income"] = g - up_g
    h["gold"] += (g - up_g) * dt
    h["food"] += (f - up_f) * dt
    h["arms"] += a * dt
    h["gold"] = min(h["gold"], 6000.0)
    h["food"] = min(h["food"], 4000.0)
    h["arms"] = min(h["arms"], 1500.0)
    if h["stance"] == "vassal":
        tribute = max(0.0, 0.08 * g) * dt
        h["gold"] -= tribute
        resources["Gold"] += tribute
    if h["trade"] and h["stance"] in ("peace", "alliance"):
        resources["Gold"] += 0.9 * dt                     # the trade pact pays you as well
    if h["food"] < 0 or h["gold"] < -40:                 # unpaid soldiers desert
        h["food"] = max(h["food"], 0.0)
        h["gold"] = max(h["gold"], -40.0)
        k = max(h["army"], key=lambda q: h["army"][q])
        h["army"][k] = max(0, h["army"][k] - 1 - n // 40)
        h["weary"] = min(100.0, h["weary"] + 1.0)
    # research
    cap = min(5.0, 1.0 + 0.6 * tech_tier + 0.03 * year)
    if h["tech"] < cap and h["gold"] > 220:
        spend = 30.0
        h["gold"] -= spend
        h["rp"] += spend * (1.0 + 0.15 * nt) / (120.0 * h["tech"] + 80.0)
        if h["rp"] >= 1.0:
            h["rp"] = 0.0
            h["tech"] = min(cap, h["tech"] + 0.25)
            if int(h["tech"]) != int(h["tech"] - 0.25):
                ai_say("%s learns new arms (tier %d)." % (h["name"], int(h["tech"])))
    # training queue
    for job in h["queue"][:]:
        job[1] -= dt
        if job[1] <= 0:
            h["army"][job[0]] += 1
            h["queue"].remove(job)
    maxq = 2 + nt
    want = ai_target_size(h, nt)
    have = n + len(h["queue"]) + (h["plan"]["n"] if h["plan"] else 0)
    mix = ai_mix(h)
    guard = 0
    while len(h["queue"]) < maxq and have < want and guard < 6:
        guard += 1
        cnt = dict(h["army"])
        for j in h["queue"]:
            cnt[j[0]] += 1
        tot = max(1, sum(cnt.values()))
        kind = max(AI_COST, key=lambda k: mix[k] - cnt[k] / float(tot))
        cg, cf, ca, tt = ai_cost(h, kind)
        reserve = 80.0 + 0.9 * n
        if h["gold"] - cg < reserve or h["food"] < cf * 3 or h["arms"] < ca:
            break
        h["gold"] -= cg
        h["food"] -= cf
        h["arms"] -= ca
        h["queue"].append([kind, tt])
        have += 1
    # the realm's garrisons mirror the real army, so lands you attack are as strong as the army behind them
    for (x, y) in tl:
        t = territories[y][x]
        tgt = clamp(8 + n * 0.6 / nt + 2 * int(h["tech"]), 8, 48)
        t["strength"] = int(round(t["strength"] + clamp(tgt - t["strength"], -2, 2)))
    h["weary"] = max(0.0, h["weary"] - (0.5 if h["plan"] else 1.2) * dt / 5.0)

# ---- supply convoys

def ai_component_path(h, sx, sy):
    # nearest other tile of the house that is connected to (sx,sy) through the house's own lands
    own = set(ai_tiles(h["name"]))
    seen = {(sx, sy): None}
    q = [(sx, sy)]
    best = None
    i = 0
    while i < len(q):
        c = q[i]
        i += 1
        if c != (sx, sy) and best is None:
            best = c
        for nb in neighbours4(*c):
            if nb in own and nb not in seen:
                seen[nb] = c
                q.append(nb)
    if best is None:
        return None
    far = q[-1]                                        # the far end of the realm is the supply depot
    if far == (sx, sy):
        far = best
    path = [(sx, sy)]
    c = far
    chain = []
    while c is not None:
        chain.append(c)
        c = seen[c]
    return chain                                       # depot ... front (the far end is the depot)

def ai_send_supply(h, plan):
    n = plan["n"]
    cargo = {"Gold": int(n * 1.2), "Food": int(n * 1.6), "Arms": int(n * 0.35)}
    if h["gold"] < cargo["Gold"] or h["food"] < cargo["Food"] or h["arms"] < cargo["Arms"]:
        return False
    chain = ai_component_path(h, plan["sx"], plan["sy"])
    h["gold"] -= cargo["Gold"]
    h["food"] -= cargo["Food"]
    h["arms"] -= cargo["Arms"]
    if chain is None:
        plan["supply"] = 0.85                          # a lone land supplies itself, badly
        plan["phase"] = "muster"
        plan["t"] = 0.0
        return True
    esc = max(2, int(round(plan["n"] * 0.08)))
    esc = min(esc, plan["n"] - 1)
    plan["esc"] = esc
    plan["n"] -= esc
    cv = {"id": ai_clock["id"], "house": h["name"], "path": [list(c) for c in chain], "i": 0, "t": 0.0,
          "cargo": cargo, "esc": esc, "plan": plan["id"]}
    ai_clock["id"] += 1
    ai_cv.append(cv)
    plan["cv"] = cv["id"]
    plan["phase"] = "convoy"
    plan["t"] = 0.0
    return True

def ai_end_convoy(cv, delivered):
    if cv in ai_cv:
        ai_cv.remove(cv)
    h = ai_h.get(cv["house"])
    if not h:
        return
    pl = h.get("plan")
    if pl and pl.get("id") == cv["plan"]:
        if delivered:
            pl["supply"] = 1.0
            pl["n"] += cv["esc"]
            pl["phase"] = "muster"
        else:
            pl["supply"] = 0.7
            pl["n"] += cv["esc"] // 3
            pl["phase"] = "muster"
            pl["t"] = -20.0                            # foraging delays the march
        pl["cv"] = None

def ai_convoy_risk(cv, x, y):
    r = 0.04
    for nb in neighbours4(x, y):
        t = territories[nb[1]][nb[0]]
        if t["owner"] == 0 and t["faction"] in ("Bandits", "Tribes"):
            r += 0.05
    r -= 0.012 * cv["esc"]
    return clamp(r, 0.02, 0.3)

def ai_update_convoys(dt):
    for cv in ai_cv[:]:
        cv["t"] += dt
        if cv["t"] < STEP_T:
            continue
        cv["t"] = 0.0
        cv["i"] += 1
        if cv["i"] >= len(cv["path"]) - 1:
            ai_end_convoy(cv, True)
            continue
        x, y = cv["path"][cv["i"]]
        h = ai_h.get(cv["house"])
        # your patrols on the border pounce on a passing convoy
        for nb in neighbours4(x, y):
            t = territories[nb[1]][nb[0]]
            if t["owner"] == 1 and t.get("guard_mode") == "PATROL":
                try:
                    ng = duty_count(tile_key("grd", nb[0], nb[1]))
                except Exception:
                    ng = 0
                if ng >= 3 and random.random() < min(0.6, 0.12 + 0.03 * ng) and not (h and h["stance"] in ("peace", "alliance", "vassal")):
                    got = {k: int(v * 0.6) for k, v in cv["cargo"].items()}
                    resources["Gold"] += got["Gold"]
                    resources["Food"] += got["Food"]
                    ai_say("Your guards at %s captured a %s supply convoy (%d gold, %d food)."
                           % (t["name"], cv["house"], got["Gold"], got["Food"]), True)
                    if h:
                        h["weary"] = min(100.0, h["weary"] + 6.0)
                    ai_end_convoy(cv, False)
                    break
        else:
            if random.random() < ai_convoy_risk(cv, x, y):
                raid = 10 + territories[y][x]["strength"] * 0.4
                esc = cv["esc"] * (ai_quality(h) if h else 1.0)
                if random.random() < esc / (esc + raid * 0.6):
                    for k in cv["cargo"]:
                        cv["cargo"][k] = int(cv["cargo"][k] * 0.9)
                else:
                    for k in cv["cargo"]:
                        cv["cargo"][k] = int(cv["cargo"][k] * 0.4)
                    cv["esc"] = int(cv["esc"] * 0.3)
                    ai_say("Raiders plundered a %s supply convoy near %s." % (cv["house"], territories[y][x]["name"]))
                    if cv["esc"] <= 0 or sum(cv["cargo"].values()) < 6:
                        ai_end_convoy(cv, False)
            continue
        if cv in ai_cv and cv["i"] >= len(cv["path"]) - 1:
            ai_end_convoy(cv, True)

# ---- war planning

def ai_at_war_with(h, t):
    if t["owner"] == 1:
        return h["stance"] == "war" or h["force_attack"]
    if t["owner"] == 2 and t.get("house") in ai_h and t.get("house") != h["name"]:
        return ai_war["on"]
    return t["owner"] == 0

def ai_defence(h, t):
    if t["owner"] == 1:
        return defence_strength() * 0.9
    if t["owner"] == 2 and t.get("house") in ai_h:
        o = ai_h[t["house"]]
        return ai_power(o) * 0.45 + t["strength"] * 0.4
    return t["strength"] * 1.0

def ai_pick_target(h):
    tl = ai_tiles(h["name"])
    elapsed = ai_elapsed()
    avail = {}
    for k in h["army"]:
        avail[k] = int(h["army"][k] * 0.5)
    commit_power = ai_power(h, avail)
    warlike = h["ruler"]["trait"] == "Warlike"
    cands = []
    seen = set()
    for (x, y) in tl:
        for nb in neighbours4(x, y):
            if nb in seen:
                continue
            nx, ny = nb
            t = territories[ny][nx]
            if t["owner"] == 2 and t.get("house") == h["name"]:
                continue
            if not ai_at_war_with(h, t):
                continue
            w = 1.0
            if t["owner"] == 1:
                if (nx, ny) == CAPITAL or t["raid"] > 0 or t.get("defending") or t.get("invade"):
                    continue
                if elapsed < 150 and not h["force_attack"]:
                    continue
                w = 1.4
            elif t["owner"] == 2:
                w = 0.8
            need = ai_defence(h, t) * (1.15 if warlike else 1.3)
            if commit_power < need:
                continue
            seen.add(nb)
            cands.append((w, nx, ny, x, y))
    if not cands:
        return None
    pick = random.random() * sum(c[0] for c in cands)
    for c in cands:
        pick -= c[0]
        if pick <= 0:
            return c
    return cands[-1]

def ai_new_plan(h):
    c = ai_pick_target(h)
    if not c:
        return
    w, nx, ny, sx, sy = c
    commit = {}
    for k in h["army"]:
        commit[k] = int(h["army"][k] * (0.5 if h["ruler"]["trait"] == "Warlike" else 0.42))
    n = sum(commit.values())
    if n < 6:
        return
    for k in commit:
        h["army"][k] -= commit[k]
    pl = {"id": ai_clock["id"], "tx": nx, "ty": ny, "sx": sx, "sy": sy, "units": commit, "n": n,
          "phase": "stage", "t": 0.0, "supply": 1.0, "cv": None, "esc": 0}
    ai_clock["id"] += 1
    h["plan"] = pl
    if not ai_send_supply(h, pl):
        # cannot afford the campaign: the soldiers go home
        for k in commit:
            h["army"][k] += commit[k]
        h["plan"] = None
        h["cool"] = 30.0

def ai_plan_power(h, pl):
    ratio = pl["n"] / float(max(1, sum(pl["units"].values())))
    cnt = {k: int(v * ratio) for k, v in pl["units"].items()}
    return ai_power(h, cnt) * pl["supply"]

def ai_return_troops(h, pl, frac=1.0):
    tot = max(1, sum(pl["units"].values()))
    for k, v in pl["units"].items():
        h["army"][k] += int(v * frac * (pl["n"] / float(tot)))
    h["plan"] = None

def ai_abort(h, why=None):
    pl = h.get("plan")
    if not pl or pl["phase"] == "engaged":
        return
    for cv in ai_cv[:]:
        if cv["plan"] == pl["id"]:
            ai_cv.remove(cv)
    ai_return_troops(h, pl, 1.0)
    h["cool"] = 60.0

def ai_run_plan(h, dt):
    pl = h["plan"]
    pl["t"] += dt
    t = territories[pl["ty"]][pl["tx"]]
    if pl["phase"] == "engaged":
        if t["owner"] != 1 or not t.get("invade"):         # settled by a battle or a timeout (hooks do the books)
            h["plan"] = None
        return
    # a treaty signed in the meantime calls the army home
    if t["owner"] == 1 and not (h["stance"] == "war" or h["force_attack"]):
        ai_abort(h)
        return
    if t["owner"] == 2 and t.get("house") == h["name"]:
        ai_abort(h)
        return
    if pl["phase"] == "convoy":
        if pl["t"] > 240:
            pl["phase"] = "muster"
        return
    if pl["phase"] == "stage":
        return
    if pl["phase"] == "muster":
        if pl["t"] < 12.0:
            return
        ai_launch(h, pl, t)

def ai_launch(h, pl, t):
    P = ai_plan_power(h, pl)
    if t["owner"] == 1:
        s = ai_strength_for(pl["n"] * ai_quality(h) * pl["supply"] * ai_morale(h))
        t["raid"] = 45.0 if not h["force_attack"] else 32.0
        t["invade"] = True
        t["raid_faction"] = "Kingdom"
        t["raid_strength"] = s
        t["raid_house"] = h["name"]
        t["raid_by"] = h["name"]
        t["raid_force"] = pl["n"]
        pl["phase"] = "engaged"
        h["force_attack"] = False
        log_event("%s marches on %s with about %d soldiers! Defend it within %ds." % (h["name"], t["name"], pl["n"], int(t["raid"])), True)
        guards_react_invasion(t, pl["tx"], pl["ty"])
        return
    D = ai_defence(h, t)
    p = P / (P + D * 1.15)
    won = random.random() < p
    frac = clamp(D / (P + D), 0.1, 0.8)
    if won:
        old = t["faction"] if t["owner"] == 0 else t.get("house", "a rival house")
        if t["owner"] == 2 and t.get("house") in ai_h:
            o = ai_h[t["house"]]
            for k in o["army"]:
                o["army"][k] = int(o["army"][k] * 0.93)
            o["weary"] = min(100.0, o["weary"] + 8.0)
        t["owner"] = 2
        t["faction"] = "Kingdom"
        t["house"] = h["name"]
        t["strength"] = int(clamp(pl["n"] * 0.5, 10, 48))
        t["stock"] = {k: 0.0 for k in RES_KEYS}
        ai_return_troops(h, pl, 1.0 - frac * 0.5)
        ai_say("%s seized %s from %s." % (h["name"], t["name"], old))
    else:
        t["strength"] = max(8, t["strength"] - 1)
        ai_return_troops(h, pl, 0.55)
        h["weary"] = min(100.0, h["weary"] + 12.0)
        ai_say("%s was thrown back at %s." % (h["name"], t["name"]))
    h["cool"] = 120.0 if h["ruler"]["trait"] != "Prudent" else 170.0
    if h["ruler"]["trait"] == "Warlike":
        h["cool"] = 90.0

def ai_after_invasion(t, held):
    nm = t.get("raid_by")
    h = ai_h.get(nm) if nm else None
    t["raid_by"] = None
    if not h:
        return
    pl = h.get("plan")
    n = int(t.get("raid_force", 0))
    t["raid_force"] = 0
    if held:
        h["weary"] = min(100.0, h["weary"] + 18.0)
        if pl:
            ai_return_troops(h, {"units": pl["units"], "n": int(pl["n"] * 0.2)}, 1.0)
            pl["n"] = 0
        h["plan"] = None
        h["cool"] = 110.0
        ai_say("%s's army broke against %s." % (nm, t["name"]))
    else:
        if pl:
            tot = max(1, sum(pl["units"].values()))
            for k, v in pl["units"].items():
                h["army"][k] += int(v * 0.75 * pl["n"] / float(tot))
            h["plan"] = None
        h["cool"] = 100.0
        h["weary"] = max(0.0, h["weary"] - 5.0)

_resolve_invasion_073 = resolve_invasion

def resolve_invasion(t):
    nm = t.get("raid_by")
    # an ally of yours sends troops when somebody else attacks you
    for h2 in ai_h.values():
        if h2["name"] != nm and h2["stance"] == "alliance" and ai_n(h2) > 20:
            t["raid_strength"] = max(6, int(t["raid_strength"] * 0.75))
            ai_say("%s sends troops to help defend %s." % (h2["name"], t["name"]), True)
            break
    _resolve_invasion_073(t)
    ai_after_invasion(t, held=(t["owner"] == 1))

_resolve_scenario_073 = resolve_scenario

def resolve_scenario(scn, victory, b, rewards):
    _resolve_scenario_073(scn, victory, b, rewards)
    if scn.get("kind") == "invasion":
        x, y = scn["tile"]
        t = territories[y][x]
        if victory and t["owner"] == 1 and t.get("raid_by"):
            ai_after_invasion(t, held=True)

# ---- diplomacy

def ai_rel_target(h):
    base = {"war": -35.0, "truce": -5.0, "peace": 18.0, "alliance": 55.0, "vassal": 0.0}[h["stance"]]
    if h["marriage"]:
        base += 15.0
    base += {"Honourable": 6, "Treacherous": -6, "Warlike": -5}.get(h["ruler"]["trait"], 0)
    return base

def ai_set_stance(h, stance):
    h["stance"] = stance
    h["since"] = ai_elapsed()
    if stance != "war":
        h["force_attack"] = False
    if stance in ("peace", "alliance", "vassal", "truce") and h.get("plan") and h["plan"]["phase"] != "engaged":
        t = territories[h["plan"]["ty"]][h["plan"]["tx"]]
        if t["owner"] == 1:
            ai_abort(h)

def ai_prop(h, act, text):
    if any(p["house"] == h["name"] for p in ai_props):
        return
    ai_props.append({"id": ai_clock["id"], "house": h["name"], "act": act, "left": 75.0, "text": text})
    ai_clock["id"] += 1
    log_event("%s: %s (see DIPLOMACY)" % (h["name"], text), True)

def ai_dip_tick(dt):
    el = ai_elapsed()
    pp = max(1.0, ai_player_power())
    for h in ai_h.values():
        if h["dead"]:
            continue
        h["rel"] += (ai_rel_target(h) - h["rel"]) * 0.03
        h["rel"] = clamp(h["rel"], -100.0, 100.0)
        P = ai_power(h)
        tr = h["ruler"]["trait"]
        if h["stance"] == "truce" and el >= h["truce_until"]:
            ai_set_stance(h, "war")
            ai_say("The truce with %s has ended." % h["name"], True)
        # offers from the AI
        if h["stance"] == "war" and not (h["plan"] and h["plan"]["phase"] == "engaged"):
            if (h["weary"] > 45 or P < 0.55 * pp) and h["rel"] > -70 and tr != "Warlike":
                ai_prop(h, "PEACE", "proposes peace")
        elif h["stance"] == "peace" and h["rel"] >= 55 and tr != "Treacherous" and random.random() < 0.06:
            ai_prop(h, "ALLIANCE", "proposes an alliance")
        elif h["stance"] in ("peace", "alliance") and not h["marriage"] and h["rel"] >= 45 and random.random() < 0.03:
            ai_prop(h, "MARRIAGE", "offers a royal marriage")
        # betrayal
        if h["stance"] in ("peace", "alliance", "truce") and el - h["since"] > 90:
            base = {"Treacherous": 0.020, "Greedy": 0.011, "Warlike": 0.008, "Prudent": 0.002, "Honourable": 0.0}[tr]
            opp = clamp(P / pp - 0.8, 0.0, 2.0)
            chance = base * opp * (1.5 if h["rel"] < 40 else 0.6) * (0.3 if h["marriage"] else 1.0)
            if h["rel"] < 15 and base > 0 and opp > 0.3 and random.random() < 0.03:
                ai_say("Relations with %s are cooling." % h["name"])
            if random.random() < chance:
                ai_set_stance(h, "war")
                h["force_attack"] = True
                h["rel"] = min(h["rel"], -45.0)
                h["marriage"] = None
                ai_say("BETRAYAL! %s breaks its treaty and marches against you!" % h["name"], True)
        # vassals rebel when you look weak
        if h["stance"] == "vassal" and (pp < 0.9 * P or h["rel"] < -25):
            ai_set_stance(h, "war")
            h["rel"] = -40.0
            ai_say("%s throws off your rule!" % h["name"], True)
        # an ally of yours fights your enemies
    allies = [h for h in ai_h.values() if h["stance"] == "alliance"]
    foes = [h for h in ai_h.values() if h["stance"] == "war"]
    if allies and foes and not ai_war["on"]:
        ai_war["on"] = True
        ai_say("%s joins your war against %s." % (allies[0]["name"], foes[0]["name"]))
    # the houses against each other
    a, b = [ai_h[n] for n in AI_NAMES]
    if ai_war["on"]:
        if a["weary"] > 45 and b["weary"] > 35 and not (allies and foes):
            ai_war["on"] = False
            ai_war["until"] = el + random.uniform(120, 240)
            ai_say("%s and %s agree to a truce." % (a["name"], b["name"]))
    elif el >= ai_war["until"] and random.random() < 0.3:
        ai_war["on"] = True
        ai_say("War breaks out again between %s and %s." % (a["name"], b["name"]))
    # expire proposals
    for p in ai_props[:]:
        p["left"] -= dt
        if p["left"] <= 0:
            ai_props.remove(p)
            h = ai_h[p["house"]]
            h["rel"] -= 2.0

def ai_year_tick():
    for h in ai_h.values():
        if h["dead"]:
            continue
        r = h["ruler"]
        r["age"] += 1
        h["gift_t"] = 0.0
        if r["age"] > 50 and random.random() < (r["age"] - 50) * 0.012:
            old = r
            h["ruler"] = ai_new_ruler(old)
            nr = h["ruler"]
            ai_say("%s of %s has died. %s %s takes the throne (%s)." % (old["name"], h["name"],
                   "Queen" if nr["female"] else "King", nr["name"], nr["trait"].lower()), True)
            h["rel"] *= 0.6
            if h["marriage"]:
                h["rel"] += 10.0
            if h["stance"] == "alliance" and not h["marriage"] and random.random() < 0.4:
                ai_set_stance(h, "peace")
                ai_say("%s's new ruler does not honour the old alliance." % h["name"], True)
            if h["stance"] == "vassal" and random.random() < 0.5:
                ai_set_stance(h, "war")
                ai_say("%s rises against you in the confusion!" % h["name"], True)
            if random.random() < 0.25:
                for k in h["army"]:
                    h["army"][k] = int(h["army"][k] * 0.85)
                h["weary"] = min(100.0, h["weary"] + 20.0)
                ai_say("A succession crisis shakes %s." % h["name"], True)

def ai_say_refuse(h, why):
    notify("%s refuses: %s" % (h["name"], why), 3.5)
    h["rel"] -= 1.0

def ai_accept_score(h, act):
    pp = max(1.0, ai_player_power())
    P = ai_power(h)
    s = h["rel"] * 0.4 + (h["weary"] - 30) * 0.5 + (pp / max(1.0, P) - 1.0) * 22.0
    tr = h["ruler"]["trait"]
    if tr == "Warlike":
        s -= 14
    elif tr == "Honourable":
        s += 5
    if h["marriage"]:
        s += 10
    return s

def ai_do(name, act):
    h = ai_h.get(name)
    if not h or h["dead"]:
        return
    if h["plan"] and h["plan"]["phase"] == "engaged" and act in ("PEACE", "TRUCE", "ALLIANCE", "VASSAL"):
        notify("%s's army is already in your land." % name, 3.0)
        return
    st = h["stance"]
    el = ai_elapsed()
    if act == "PEACE":
        s = ai_accept_score(h, act)
        if s >= 0:
            ai_set_stance(h, "peace")
            h["rel"] += 12
            h["weary"] = max(0.0, h["weary"] - 10)
            ai_say("Peace with %s." % name, True)
        else:
            ai_say_refuse(h, "they still believe they can win." if h["weary"] < 40 else "the price is too low.")
    elif act == "TRUCE":
        s = ai_accept_score(h, act) + 18
        if s >= 0:
            ai_set_stance(h, "truce")
            h["truce_until"] = el + 180.0
            ai_say("A truce with %s for three years." % name, True)
        else:
            ai_say_refuse(h, "no truce.")
    elif act == "ALLIANCE":
        need = 45 - (10 if h["marriage"] else 0)
        if st != "peace" or h["rel"] < need:
            ai_say_refuse(h, "they do not trust you enough (need relations %d)." % need)
        elif h["ruler"]["trait"] == "Treacherous" and random.random() < 0.3:
            ai_say_refuse(h, "they have other plans.")
        else:
            ai_set_stance(h, "alliance")
            h["rel"] += 10
            ai_say("Alliance with %s!" % name, True)
    elif act == "MARRIAGE":
        if st not in ("peace", "alliance") or h["rel"] < 20 or h["marriage"]:
            ai_say_refuse(h, "no match is possible now.")
        elif resources["Gold"] < 300:
            notify("The dowry is 300 gold.", 3.0)
        else:
            resources["Gold"] -= 300
            h["marriage"] = {"year": year}
            h["rel"] = min(100, h["rel"] + 25)
            ai_say("A royal marriage binds your house to %s." % name, True)
    elif act == "TRADE":
        if st not in ("peace", "alliance") or h["rel"] < 0:
            ai_say_refuse(h, "no trade without peace.")
        elif h["trade"]:
            h["trade"] = False
            ai_say("The trade pact with %s ends." % name)
        elif resources["Gold"] < 100:
            notify("Setting up a trade pact costs 100 gold.", 3.0)
        else:
            resources["Gold"] -= 100
            h["trade"] = True
            h["rel"] += 4
            ai_say("Trade pact with %s: gold flows both ways." % name, True)
    elif act == "GIFT":
        if resources["Gold"] < 200:
            notify("A gift is 200 gold.", 3.0)
        elif h["gift_t"] >= 20:
            notify("%s has had enough gifts this year." % name, 3.0)
        else:
            resources["Gold"] -= 200
            h["gold"] += 200
            g = 12 if h["ruler"]["trait"] == "Greedy" else 8
            h["gift_t"] += g
            h["rel"] = min(100, h["rel"] + g)
            notify("%s is pleased with the gift." % name, 3.0)
    elif act == "VASSAL":
        pp = ai_player_power()
        P = ai_power(h)
        if st in ("alliance",):
            return
        if pp >= 1.8 * P and h["weary"] >= 30:
            ai_set_stance(h, "vassal")
            h["rel"] = 0.0
            ai_say("%s kneels: it is now your vassal and pays tribute." % name, True)
        else:
            h["rel"] -= 20
            ai_say_refuse(h, "they are not beaten yet (need 1.8x their strength and a war-weary foe).")
    elif act == "WAR":
        broke = st in ("peace", "alliance", "truce", "vassal")
        ai_set_stance(h, "war")
        h["rel"] -= 30 if broke else 0
        if broke:
            for o in ai_h.values():
                if o is not h:
                    o["rel"] -= 8
            ai_say("You declared war on %s." % name, True)
    elif act == "BREAK":
        ai_set_stance(h, "peace")
        h["rel"] -= 25
        ai_say("You broke the alliance with %s." % name, True)
    elif act == "RELEASE":
        ai_set_stance(h, "peace")
        h["rel"] += 20
        ai_say("%s is released from vassalage." % name, True)

def ai_answer(pid, yes):
    p = next((q for q in ai_props if q["id"] == pid), None)
    if not p:
        return
    ai_props.remove(p)
    h = ai_h[p["house"]]
    if not yes:
        h["rel"] -= 3
        return
    if p["act"] == "PEACE":
        ai_set_stance(h, "peace")
        h["rel"] += 10
        ai_say("Peace with %s." % h["name"], True)
    elif p["act"] == "ALLIANCE" and h["stance"] == "peace":
        ai_set_stance(h, "alliance")
        h["rel"] += 8
        ai_say("Alliance with %s!" % h["name"], True)
    elif p["act"] == "MARRIAGE" and not h["marriage"]:
        h["marriage"] = {"year": year}
        h["rel"] = min(100, h["rel"] + 25)
        ai_say("A royal marriage binds your house to %s." % h["name"], True)

# ---- the tick

def ai_update(dt):
    ai_ensure()
    c = ai_clock
    c["econ"] += dt
    c["cv"] += dt
    c["dip"] += dt
    c["year"] += dt
    if c["cv"] >= 1.0:
        ai_update_convoys(c["cv"])
        c["cv"] = 0.0
    if c["econ"] >= 5.0:
        step = c["econ"]
        c["econ"] = 0.0
        for h in ai_h.values():
            ai_econ(h, step)
            if h["dead"]:
                continue
            if h["plan"]:
                ai_run_plan(h, step)
            else:
                h["cool"] -= step
                if h["cool"] <= 0 and ai_n(h) >= 10 and (h["stance"] == "war" or ai_war["on"]) \
                        and ai_elapsed() > 60:
                    ai_new_plan(h)
                    if not h["plan"]:
                        h["cool"] = 25.0
    if c["dip"] >= 10.0:
        step = c["dip"]
        c["dip"] = 0.0
        ai_dip_tick(step)
    if c["year"] >= 60.0:
        c["year"] = 0.0
        ai_year_tick()

_update_world_073 = update_world

def update_world(dt):
    if mp["on"]:
        return
    ai_update(dt)
    _update_world_073(dt)

def world_tick():
    # The old dice-roll war is gone: the houses now act through ai_update (plans, supplies, real armies).
    return

# ---- player actions on the AI

_ai_conquer_note = {"t": 0}

def ai_button(key):
    global state
    if key == "AIDIP_OPEN":
        ai_ensure()
        state = "AIDIP"
        return True
    if key == "AIDIP_BACK":
        state = "MAP"
        return True
    if key.startswith("AID_"):
        _p, act, nm = key.split("_", 2)
        ai_do(nm.replace("~", " "), act)
        return True
    if key.startswith("AIP_"):
        _p, ans, pid = key.split("_")
        ai_answer(int(pid), ans == "Y")
        return True
    if key == "CONQUER":
        x, y = selected_tile
        t = territories[y][x]
        h = ai_h.get(t.get("house")) if t["owner"] == 2 else None
        if h and h["stance"] in ("peace", "alliance", "truce", "vassal"):
            if h["stance"] in ("alliance", "vassal"):
                notify("End the %s with %s first (DIPLOMACY)." % (h["stance"], h["name"]), 3.5)
                return True
            ai_set_stance(h, "war")
            h["rel"] -= 30
            for o in ai_h.values():
                if o is not h:
                    o["rel"] -= 8
            ai_say("You broke the %s and attacked %s!" % ("treaty", h["name"]), True)
    return False

# ---- save / load

_snapshot_073 = snapshot

def snapshot():
    d = _snapshot_073()
    d["ai_h"] = ai_h
    d["ai_cv"] = ai_cv
    d["ai_props"] = ai_props
    d["ai_log"] = ai_log_l
    d["ai_clock"] = ai_clock
    d["ai_war"] = ai_war
    return d

_apply_snapshot_073 = apply_snapshot

def apply_snapshot(d):
    _apply_snapshot_073(d)
    ai_reset()
    try:
        for k, v in (d.get("ai_h") or {}).items():
            ai_h[k] = v
        ai_cv.extend(d.get("ai_cv") or [])
        ai_props.extend(d.get("ai_props") or [])
        ai_log_l.extend(d.get("ai_log") or [])
        ai_clock.update(d.get("ai_clock") or {})
        ai_war.update(d.get("ai_war") or {})
        for h in ai_h.values():                   # fill anything a future version adds
            base = ai_new_house(h["name"])
            for k, v in base.items():
                h.setdefault(k, v)
    except Exception:
        ai_reset()
    ai_ensure()

# ---- the DIPLOMACY screen

def ai_mood(h):
    if h["stance"] == "war":
        if h["plan"] and h["plan"]["phase"] == "engaged":
            return "armies in your land"
        if h["plan"]:
            return "gathering an army"
        if h["weary"] > 45:
            return "weary of war"
        return "watching your borders"
    return {"truce": "ceasefire holds", "peace": "at peace", "alliance": "loyal ally",
            "vassal": "pays tribute"}[h["stance"]]

def ai_buttons_for(h):
    st = h["stance"]
    if st == "war":
        return [("PEACE", "OFFER PEACE"), ("TRUCE", "OFFER TRUCE"), ("GIFT", "GIFT 200g"), ("VASSAL", "DEMAND VASSAL")]
    if st == "truce":
        return [("PEACE", "OFFER PEACE"), ("GIFT", "GIFT 200g"), ("WAR", "DECLARE WAR")]
    if st == "peace":
        return [("ALLIANCE", "ALLIANCE"), ("MARRIAGE", "MARRIAGE 300g"),
                ("TRADE", "END TRADE" if h["trade"] else "TRADE PACT"), ("GIFT", "GIFT 200g"),
                ("VASSAL", "DEMAND VASSAL"), ("WAR", "DECLARE WAR")]
    if st == "alliance":
        return [("MARRIAGE", "MARRIAGE 300g"), ("TRADE", "END TRADE" if h["trade"] else "TRADE PACT"),
                ("GIFT", "GIFT 200g"), ("BREAK", "BREAK ALLIANCE")]
    return [("GIFT", "GIFT 200g"), ("RELEASE", "RELEASE VASSAL")]

def draw_ai_card(h, x0):
    col = HOUSES.get(h["name"], (160, 160, 160))
    panel((x0, 98, 466, 322))
    pygame.draw.rect(canvas, col, (x0 + 8, 106, 8, 36))
    draw_text(h["name"].upper(), x0 + 24, 104, COLORS["gold"], SMALL)
    r = h["ruler"]
    draw_text("%s %s, age %d, %s" % ("Queen" if r["female"] else "King", r["name"], r["age"], AI_TRAIT_TXT[r["trait"]]),
              x0 + 24, 124, COLORS["white"], TINY)
    sc = AI_STANCE_COL[h["stance"]]
    pygame.draw.rect(canvas, sc, (x0 + 330, 106, 126, 24), border_radius=6)
    draw_text(h["stance"].upper(), x0 + 342, 110, (20, 20, 18), TINY)
    # relations bar
    draw_text("Relations", x0 + 14, 152, COLORS["grey"], TINY)
    bx, bw = x0 + 90, 250
    pygame.draw.rect(canvas, (60, 56, 46), (bx, 152, bw, 12))
    mid = bx + bw // 2
    v = int(clamp(h["rel"], -100, 100))
    if v >= 0:
        pygame.draw.rect(canvas, (100, 180, 110), (mid, 152, int(bw / 2 * v / 100.0), 12))
    else:
        pygame.draw.rect(canvas, (210, 90, 70), (mid + int(bw / 2 * v / 100.0), 152, int(bw / 2 * -v / 100.0), 12))
    pygame.draw.line(canvas, COLORS["white"], (mid, 150), (mid, 166), 1)
    draw_text("%+d" % v, bx + bw + 8, 151, COLORS["white"], TINY)
    n = ai_n(h)
    est = int(round(n / 10.0)) * 10
    draw_text("Lands %d   Army ~%d   Arms tier %d   Mood: %s" % (h["tiles_n"], est, int(h["tech"]), ai_mood(h)),
              x0 + 14, 176, COLORS["white"], TINY)
    pp = ai_player_power()
    P = ai_power(h)
    ratio = P / max(1.0, pp)
    txt = "much weaker than you" if ratio < 0.5 else "weaker than you" if ratio < 0.85 else "about your equal" \
        if ratio < 1.2 else "stronger than you" if ratio < 1.8 else "far stronger than you"
    draw_text("Strength: " + txt, x0 + 14, 194, COLORS["grey"], TINY)
    extra = []
    if h["marriage"]:
        extra.append("royal marriage")
    if h["trade"]:
        extra.append("trade pact")
    if h["stance"] == "vassal":
        extra.append("tribute %d gold/yr" % int(max(0.0, 0.08 * ai_income(h, ai_tiles(h["name"]))[0]) * 60))
    if h["stance"] == "truce":
        extra.append("truce ends in %ds" % max(0, int(h["truce_until"] - ai_elapsed())))
    if h["plan"]:
        ph = {"stage": "preparing", "convoy": "supply convoy on the road", "muster": "mustering",
              "engaged": "attacking"}.get(h["plan"]["phase"], "")
        extra.append("army: " + ph)
    draw_text("  ".join(extra)[:70] if extra else "No treaties.", x0 + 14, 212, (235, 220, 170), TINY)
    cvn = sum(1 for c in ai_cv if c["house"] == h["name"])
    draw_text("Supply convoys on the road: %d" % cvn, x0 + 14, 230, COLORS["grey"], TINY)
    bl = ai_buttons_for(h)
    nm = h["name"].replace(" ", "~")
    for i, (act, lab) in enumerate(bl):
        bx2 = x0 + 12 + (i % 2) * 226
        by2 = 256 + (i // 2) * 50
        c = COLORS["red"] if act in ("WAR", "BREAK") else COLORS["green"] if act in ("PEACE", "ALLIANCE", "MARRIAGE") else COLORS["panel2"]
        button("AID_%s_%s" % (act, nm), lab, bx2, by2, 216, 42, c, SMALL)

def draw_ai_diplo():
    ai_ensure()
    canvas.fill((44, 50, 40))
    draw_topbar()
    draw_text("DIPLOMACY", 25, 67, COLORS["gold"])
    button("AIDIP_BACK", "< MAP", 848, 62, 108, 28, COLORS["panel2"], TINY)
    draw_ai_card(ai_h[AI_NAMES[0]], 14)
    draw_ai_card(ai_h[AI_NAMES[1]], 480)
    y = 426
    if ai_props:
        for p in ai_props[:2]:
            panel((14, y, 932, 32))
            draw_text("%s %s (%ds)" % (p["house"], p["text"], int(p["left"])), 24, y + 8, COLORS["gold"], TINY)
            button("AIP_Y_%d" % p["id"], "ACCEPT", 700, y + 3, 110, 26, COLORS["green"], TINY)
            button("AIP_N_%d" % p["id"], "REFUSE", 822, y + 3, 110, 26, COLORS["red"], TINY)
            y += 36
    else:
        draw_text("No offers waiting.", 24, y + 6, COLORS["grey"], TINY)
        y += 24
    y += 4
    draw_text("RECENT NEWS", 14, y, COLORS["gold"], TINY)
    for i, line in enumerate(ai_log_l[-5:]):
        draw_text(line[:78], 14, y + 18 + i * 16, COLORS["white"], TINY)

_draw_world_map_073 = draw_world_map

def draw_world_map():
    _draw_world_map_073()
    ai_ensure()
    canvas.set_clip(pygame.Rect(*MAP_VIEW))
    for cv in ai_cv:
        i = cv["i"]
        if i + 1 >= len(cv["path"]):
            continue
        f = min(1.0, cv["t"] / STEP_T)
        a, b2 = map_rect(*cv["path"][i]), map_rect(*cv["path"][i + 1])
        px = a.centerx + (b2.centerx - a.centerx) * f
        py = a.centery + (b2.centery - a.centery) * f
        col = HOUSES.get(cv["house"], (200, 200, 200))
        pygame.draw.rect(canvas, col, (int(px) - 4, int(py) - 3, 9, 7))
        pygame.draw.rect(canvas, (20, 18, 14), (int(px) - 4, int(py) - 3, 9, 7), 1)
        pygame.draw.line(canvas, (240, 230, 200), (int(px), int(py) - 3), (int(px), int(py) - 8), 1)
    canvas.set_clip(None)
    hot = any(p for p in ai_props)
    button("AIDIP_OPEN", "DIPLOMACY" + (" !" if hot else ""), 160, 62, 148, 28,
           COLORS["gold"] if hot else COLORS["blue"], TINY)

# ---- backup units at a convoy ambush attack; only the escort guards the wagons

_desired_order_073 = desired_order

def desired_order(b, side, sq, T, ratio, foes, foe_sqs):
    if sq.get("backup") and side == "player" and b.get("convoy_pos") and b["t"] >= DEPLOY_TIME + 2:
        alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
        if alive:
            dead_frac = 1.0 - len(alive) / float(max(1, sq["start"]))
            if dead_frac < 0.6:
                o = desired_order_raw(b, side, sq, T, ratio, foes, foe_sqs)
                if o in ("CHARGE", "ADVANCE", "FLANK"):
                    return o
    return _desired_order_073(b, side, sq, T, ratio, foes, foe_sqs)

# -------------------- 0.7.4: BATTLE ENGINE, PART A: regiments, armies, deployment --------------------
# Regiments think, commanders decide, soldiers execute.  A regiment is a squad with its own morale and
# deployment (position, formation shape, frontage).  Regiments belong to armies, each led by an army
# commander.  Everything here works on top of the old squad engine, so old saves and small fights still work.

REG_CAP = {"Infantry": 70, "Spearmen": 50, "Archers": 50, "Cavalry": 50}
FORMS = ("LINE", "DEEP", "SQUARE", "WEDGE", "LOOSE")
WIDS = (("NARROW", 150.0), ("STANDARD", 260.0), ("EXTENDED", 380.0), ("VERY WIDE", 500.0))
POSS = ("LEFT", "CENTER", "RIGHT", "RESERVE")
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI"]
BIG_MIN = 40                                     # soldiers per side from which the new deployment is used
ARMY_NAMES = ("First Army", "Second Army", "Third Army", "Fourth Army")
SP_LAT = {"Infantry": 21.0, "Spearmen": 21.0, "Archers": 23.0, "Cavalry": 30.0}
SP_DEP = {"Infantry": 19.0, "Spearmen": 19.0, "Archers": 21.0, "Cavalry": 34.0}

def build_squads(units, side):
    squads = {}
    num = 0
    for kind in UNIT_ORDER:
        us = [u for u in units if u.side == side and u.kind == kind and not u.support]
        if not us:
            continue
        us.sort(key=lambda u: u.home[1])
        limit = 12 if kind == "Cavalry" else 16
        k = max(2 if len(us) >= limit else 1, int(math.ceil(len(us) / float(REG_CAP[kind]))))
        groups = []
        for gi in range(k):                                  # contiguous strips, as even as possible
            groups.append(us[len(us) * gi // k: len(us) * (gi + 1) // k])
        for gi, grp in enumerate(groups):
            if not grp:
                continue
            num += 1
            sq = {"kind": kind, "side": side, "units": grp, "order": "ADVANCE",
                  "pending": None, "order_t": -99.0, "flash": 0.0, "shock": 0.0, "routed": False,
                  "start": len(grp), "disc": sum(u.disc for u in grp) / float(len(grp)),
                  "idx": gi + 1, "num": num,
                  "label": kind if k == 1 else "%s %s" % (kind, ROMAN[min(gi, len(ROMAN) - 1)])}
            for u in grp:
                u.sq = sq
            ax = sum(u.home[0] for u in grp) / len(grp)
            ay = sum(u.home[1] for u in grp) / len(grp)
            sq.update({"form": kind != "Cavalry", "ax": ax, "ay": ay, "ax0": ax,
                       "speed": min(u.speed for u in grp)})
            for u in grp:
                u.off = (u.home[0] - ax, u.home[1] - ay)
            squads[kind if gi == 0 else kind + " " + str(gi + 1)] = sq
    return squads

def reg_name(sq):
    return sq.get("label") or sq.get("kind", "?")

def regs_of(b, side, live=False):
    out = []
    for sq in b["squads"][side].values():
        if sq.get("backup"):
            continue
        if live and not [u for u in sq["units"] if u.alive and not u.support]:
            continue
        out.append(sq)
    return out

def reg_alive(sq):
    return [u for u in sq["units"] if u.alive and not u.support and u.state != "rout"]

# ---- formation geometry

def reg_geom(sq):
    """Slots (back, lat) for a regiment, front rank first, plus its width and depth in pixels."""
    n = len([u for u in sq["units"] if not u.support])
    dep = sq["dep"]
    kind = sq["kind"]
    form, wid = dep["form"], dep["wid"]
    sl, sd = SP_LAT[kind], SP_DEP[kind]
    if form == "LOOSE":
        sl, sd = sl * 1.7, sd * 1.5
    W = WIDS[wid - 1][1]
    per = max(2, int(W // sl))
    if form == "DEEP":
        per = max(2, int(per * 0.55))
    elif form == "SQUARE":
        per = max(2, int(math.sqrt(n * sd / sl) + 0.5))
    per = max(1, min(per, n))
    slots = []
    if form == "WEDGE":
        r = 0
        left = n
        while left > 0:
            cnt = min(left, 1 + 2 * r)
            for i in range(cnt):
                slots.append((r * sd, (i - (cnt - 1) / 2.0) * sl))
            left -= cnt
            r += 1
    else:
        r = 0
        left = n
        while left > 0:
            cnt = min(left, per)
            for i in range(cnt):
                slots.append((r * sd, (i - (cnt - 1) / 2.0) * sl))
            left -= cnt
            r += 1
    w = (max([abs(s[1]) for s in slots]) * 2 + 20.0) if slots else 20.0
    depth = (max([s[0] for s in slots]) + 20.0) if slots else 20.0
    return {"slots": slots, "w": w, "depth": depth, "n": n}

def reg_defmods(sq):
    form, wid = sq["dep"]["form"], sq["dep"]["wid"]
    m, r = 1.0, 1.0                                          # damage taken: melee, ranged
    if wid == 3:
        m, r = 1.06, 1.05
    elif wid >= 4:
        m, r = 1.15, 1.12
    if form == "DEEP":
        m *= 0.93
    elif form == "SQUARE":
        m *= 0.95
        r *= 0.97
    elif form == "WEDGE":
        m *= 1.05
    elif form == "LOOSE":
        r *= 0.86
        m *= 1.08
    sq["defm"] = m
    sq["defr"] = r

# ---- commanders' personality

STYLE_AGG = {"Shock & Breakthrough": 0.8, "Flank-Heavy": 0.7, "Headhunter": 0.75, "Opportunist": 0.7,
             "Missile-First": 0.5, "Ambush & Terrain": 0.45, "Counter-Puncher": 0.35,
             "Disciplined Anchor": 0.3, "Attrition & Supply": 0.35}

def supreme_traits(b, side):
    T = max(1, tactics_of(b, side))
    st = (b.get("style") or {}).get(side) or ""
    agg = STYLE_AGG.get(st, 0.5)
    sqs = regs_of(b, side)
    dis = sum(s["disc"] for s in sqs) / float(max(1, len(sqs))) / 10.0
    if side == "enemy":
        fac = b.get("faction", "Kingdom")
        dis *= {"Bandits": 0.7, "Tribes": 0.85, "Free Folk": 1.0, "Kingdom": 1.1}.get(fac, 1.0)
    return {"agg": clamp(agg + random.uniform(-0.08, 0.08), 0.1, 0.95), "cau": 0.0,
            "int": clamp(0.12 + 0.085 * T, 0.1, 0.97), "dis": clamp(dis, 0.1, 1.0),
            "ini": clamp(random.uniform(0.3, 0.8), 0.1, 0.95),
            "lead": clamp(0.3 + 0.06 * T, 0.2, 0.95)}

def army_traits(sup):
    t = {}
    for k in ("agg", "int", "dis", "ini", "lead"):
        t[k] = clamp(sup[k] + random.gauss(0, 0.08), 0.05, 0.98)
    t["cau"] = clamp(1.0 - t["agg"] + random.gauss(0, 0.05), 0.05, 0.98)
    return t

# ---- automatic deployment (what a commander would choose)

def auto_specs(b, side, tr):
    regs = regs_of(b, side, True)
    name = (b.get("tactic") or {}).get(side)
    tx, ty = b["target"]
    sg = 1 if (tx + ty + (1 if side == "enemy" else 0)) % 2 else -1
    agg, cau = tr["agg"], tr["cau"]
    by = {k: [s for s in regs if s["kind"] == k] for k in UNIT_ORDER}
    nin = len(by["Infantry"])
    inf_form = "LINE"
    inf_wid = 2 + (1 if agg > 0.68 else 0) - (1 if cau > 0.72 else 0)
    if name in ("Shield Wall", "Wagenburg", "Defense in Depth", "Crossing the T / Funnel"):
        inf_form, inf_wid = "DEEP", 2
    elif name in ("Feigned Retreat", "Ambush from Dead Ground"):
        inf_form, inf_wid = "LOOSE", 3
    elif name == "Hammer and Anvil":
        inf_wid = 3
    for i, sq in enumerate(by["Infantry"]):
        pos = "CENTER"
        if nin >= 3 and i == nin - 1 and agg < 0.72:
            pos = "RESERVE"
        sq["dep"] = {"pos": pos, "form": inf_form, "wid": int(clamp(inf_wid, 1, 4))}
    for i, sq in enumerate(by["Spearmen"]):
        pos = ("LEFT", "RIGHT", "CENTER")[i % 3] if len(by["Spearmen"]) > 1 else "CENTER"
        sq["dep"] = {"pos": pos, "form": "DEEP" if name in ("Defense in Depth", "Wagenburg") else "LINE",
                     "wid": 2 if len(by["Spearmen"]) > 1 else int(clamp(inf_wid, 1, 3))}
    for i, sq in enumerate(by["Archers"]):
        pos = ("CENTER", "LEFT", "RIGHT")[i % 3]
        form = "LOOSE" if name == "Skirmish Screen & Volley" else "LINE"
        sq["dep"] = {"pos": pos, "form": form, "wid": 3 if (agg > 0.6 or name == "Crossing the T / Funnel") else 2}
    ncv = len(by["Cavalry"])
    for i, sq in enumerate(by["Cavalry"]):
        if ncv == 1:
            pos = "RIGHT" if sg > 0 else "LEFT"
        else:
            pos = ("LEFT", "RIGHT", "RESERVE")[i % 3]
        form = "WEDGE" if (agg > 0.66 or name in ("Counter-Charge",)) else "LINE"
        if name in ("Counter-Charge", "False Gap / Lure the Center", "Defense in Depth", "Wagenburg"):
            pos = "RESERVE"
        sq["dep"] = {"pos": pos, "form": form, "wid": 2}
    if name == "Ambush from Dead Ground":
        side_pos = "RIGHT" if sg > 0 else "LEFT"
        for sq in regs:
            if sq["dep"]["pos"] != "RESERVE":
                sq["dep"]["pos"] = side_pos
    elif name == "Oblique Order":
        side_pos = "RIGHT" if sg > 0 else "LEFT"
        for sq in by["Infantry"] + by["Spearmen"]:
            sq["dep"]["pos"] = side_pos if sq["dep"]["pos"] == "CENTER" else sq["dep"]["pos"]
            sq["dep"]["form"] = "DEEP"
            sq["dep"]["wid"] = 3
    for sq in regs:
        sq["dep"].setdefault("prio", sq["num"])
        reg_defmods(sq)

# ---- placing regiments

def deploy_plan(b, side):
    """Work out where every regiment of one side stands. Returns a list of plans (nothing is moved)."""
    d, fx, mid = _frame_of(side)
    ysg = 1 if side == "player" else -1
    regs = regs_of(b, side, True)
    geo = {}
    for sq in regs:
        geo[id(sq)] = reg_geom(sq)

    def layer_of(sq):
        if sq["dep"]["pos"] == "RESERVE":
            return 2
        return 1 if sq["kind"] == "Archers" else 0
    H = WORLD_H - 100.0
    for ly in (0, 1, 2):
        grp = [s for s in regs if layer_of(s) == ly]
        for _ in range(24):
            tot = sum(geo[id(s)]["w"] for s in grp) + 16.0 * max(0, len(grp) - 1)
            if tot <= H:
                break
            wide = [s for s in grp if s["dep"]["wid"] > 1]
            if not wide:
                break
            s = max(wide, key=lambda q: geo[id(q)]["w"])
            s["dep"]["wid"] -= 1
            geo[id(s)] = reg_geom(s)
    fd = max([geo[id(s)]["depth"] for s in regs if layer_of(s) == 0] or [0.0])
    sd = max([geo[id(s)]["depth"] for s in regs if layer_of(s) == 1] or [0.0])
    fd, sd = min(fd, 170.0), min(sd, 120.0)
    off = {0: 0.0, 1: fd + 34.0}
    off[2] = off[1] + (sd + 34.0 if sd else 0.0) + (0.0 if sd else 30.0)
    plans = []
    for ly in (0, 1, 2):
        grp = [s for s in regs if layer_of(s) == ly]
        if not grp:
            continue
        bands = {"LEFT": [], "CENTER": [], "RIGHT": []}
        for s in grp:
            bands[s["dep"]["pos"] if s["dep"]["pos"] != "RESERVE" else "CENTER"].append(s)
        for k in bands:
            bands[k].sort(key=lambda q: (q["dep"].get("prio", 0), q["num"]))
        ext = {k: sum(geo[id(s)]["w"] for s in v) + 16.0 * max(0, len(v) - 1) for k, v in bands.items()}
        lat_of = {}
        c0 = -ext["CENTER"] / 2.0
        cur = c0
        for s in bands["CENTER"]:
            lat_of[id(s)] = cur + geo[id(s)]["w"] / 2.0
            cur += geo[id(s)]["w"] + 16.0
        inner = c0 - 26.0 if bands["CENTER"] else -12.0
        for s in bands["LEFT"]:
            lat_of[id(s)] = inner - geo[id(s)]["w"] / 2.0
            inner -= geo[id(s)]["w"] + 16.0
        inner = (c0 + ext["CENTER"] + 26.0) if bands["CENTER"] else 12.0
        for s in bands["RIGHT"]:
            lat_of[id(s)] = inner + geo[id(s)]["w"] / 2.0
            inner += geo[id(s)]["w"] + 16.0
        if lat_of:
            lo = min(lat_of[id(s)] - geo[id(s)]["w"] / 2.0 for s in grp)
            hi = max(lat_of[id(s)] + geo[id(s)]["w"] / 2.0 for s in grp)
            shift = 0.0
            if lo < -H / 2.0:
                shift = -H / 2.0 - lo
            elif hi > H / 2.0:
                shift = H / 2.0 - hi
            if lo < -H / 2.0 and hi > H / 2.0:
                shift = 0.0
            for s in grp:
                lat_of[id(s)] += shift
        for s in grp:
            g = geo[id(s)]
            lat = lat_of[id(s)]
            xf = fx - d * off[ly]
            if s["dep"]["form"] == "WEDGE":
                xf += d * 14.0
            homes = []
            for (back, sl) in g["slots"]:
                homes.append((clamp(xf - d * back, 24, WORLD_W - 24), clamp(mid + ysg * (lat + sl), 34, WORLD_H - 34)))
            ax = sum(h[0] for h in homes) / len(homes)
            ay = sum(h[1] for h in homes) / len(homes)
            plans.append({"sq": s, "homes": homes, "ax": ax, "ay": ay, "w": g["w"], "depth": g["depth"],
                          "layer": ly, "lat": lat})
    return plans

def deploy_commit(b, side, plans=None):
    if plans is None:
        plans = deploy_plan(b, side)
    d, fx, mid = _frame_of(side)
    for p in plans:
        sq = p["sq"]
        us = [u for u in sq["units"] if not u.support]
        ld = sq.get("leader")
        us.sort(key=lambda u: (0 if u is ld else 1, -u.rank, -u.maxhp))
        # the best soldiers take the front rank; rear ranks fill behind
        order = sorted(range(len(p["homes"])), key=lambda i: ((fx - p["homes"][i][0]) * d, abs(p["homes"][i][1] - p["ay"])))
        for u, i in zip(us, order):
            hx, hy = p["homes"][i]
            u.home = (hx, hy)
            u.x = hx - d * 170.0
            u.y = hy
            u.hold = None
            u.flank = mid - FLANK_DY if hy < mid else mid + FLANK_DY
            u.off = (hx - p["ax"], hy - p["ay"])
        sq["ax"], sq["ay"], sq["ax0"] = p["ax"], p["ay"], p["ax"]
        sq["slots"] = [(h[0] - p["ax"], h[1] - p["ay"]) for h in [p["homes"][i] for i in order]]
        sq["pos_lat"] = p["lat"]
        sq["layer"] = p["layer"]
        sq["hold_ref"] = None
        reg_defmods(sq)

def reg_reform(b, sq, form=None, wid=None, pos=None):
    """Change a regiment's shape in the field: its soldiers walk to their new places (nobody teleports)."""
    if form:
        sq["dep"]["form"] = form
    if wid:
        sq["dep"]["wid"] = int(clamp(wid, 1, 4))
    g = reg_geom(sq)
    d = 1 if sq["side"] == "player" else -1
    ysg = 1 if sq["side"] == "player" else -1
    us = [u for u in sq["units"] if u.alive and not u.support and u.state != "rout"]
    if not us:
        return
    g = None
    n_old = len([u for u in sq["units"] if not u.support])
    # geometry is for the living soldiers only
    tmp = dict(sq)
    tmp["units"] = us
    g = reg_geom(tmp)
    us.sort(key=lambda u: (0 if u is sq.get("leader") else 1, -u.rank, -u.maxhp))
    order = sorted(range(len(g["slots"])), key=lambda i: (g["slots"][i][0], abs(g["slots"][i][1])))
    ax, ay = sq["ax"], sq["ay"]
    cy = sum(s[0] for s in g["slots"]) / len(g["slots"])
    for u, i in zip(us, order):
        back, lat = g["slots"][i]
        u.off = (-d * (back - cy), ysg * lat)
    sq["slots"] = [(-d * (g["slots"][i][0] - cy), ysg * g["slots"][i][1]) for i in order]
    reg_defmods(sq)
    sq["reform_t"] = b["t"]
    if sq["order"] in ("HOLD", "SHIELD WALL"):
        form_hold(b, sq)
    ev_log(b, sq["side"], "%s forms %s, %s." % (reg_name(sq), sq["dep"]["form"].lower(), WIDS[sq["dep"]["wid"] - 1][0].lower()))

# ---- armies

def assign_armies(b, side):
    regs = regs_of(b, side, True)
    n = sum(len(reg_alive(s)) for s in regs)
    groups = []
    band = lambda s: s["dep"]["pos"]
    if n < 100 or len(regs) < 3:
        groups = [regs]
    elif n < 200:
        cav = [s for s in regs if s["kind"] == "Cavalry"]
        wings = [s for s in regs if band(s) in ("LEFT", "RIGHT") and s["kind"] != "Cavalry"]
        mobile = cav + wings[:1]
        if not mobile:
            inf = [s for s in regs if s["kind"] in ("Infantry", "Spearmen")]
            mobile = inf[len(inf) // 2:]
        mob = set(id(s) for s in mobile)
        main = [s for s in regs if id(s) not in mob]
        groups = [main, mobile] if main and mobile else [regs]
    else:
        # left wing, centre and right wing by where the regiments actually stand
        srt = sorted(regs, key=lambda s: s.get("pos_lat", 0.0) + (0.0001 * s["num"]))
        tot = float(max(1, n))
        groups, cur, acc = [], [], 0.0
        for s in srt:
            cur.append(s)
            acc += len(reg_alive(s))
            if acc >= tot / 3.0 * (len(groups) + 1) and len(groups) < 2:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        groups = [g for g in groups if g]
        if len(groups) > 1:
            groups = [groups[1]] + [groups[0]] + groups[2:]                    # the centre army is First
        if n >= 450:
            arch = [s for s in groups[0] if s["kind"] == "Archers"]
            if arch and len(groups[0]) - len(arch) >= 1:
                ids = set(id(s) for s in arch)
                groups[0] = [s for s in groups[0] if id(s) not in ids]
                groups.append(arch)
        if len(groups) == 1:
            groups = [regs]
    sup = b["sup_tr"][side]
    for old in b["armies"].get(side, []):
        if old.get("cmdr") is not None:
            old.get("cmdr").acmd = False
    armies = []
    for i, g in enumerate(groups[:4]):
        A = {"id": i, "side": side, "name": ARMY_NAMES[i], "regs": g, "cmdr": None, "cname": "", "mor": 80.0,
             "tr": army_traits(sup), "down_t": 0.0, "imp": 0.0, "regroup": 0.0}
        for s in g:
            s["army"] = A
        armies.append(A)
    for sq in regs:
        if "army" not in sq or not any(sq["army"] is a for a in armies):
            sq["army"] = armies[0]
            armies[0]["regs"].append(sq)
    b["armies"][side] = armies
    for A in armies:
        pick_army_commander(b, A)

def commander_title(u):
    if u.rank >= 7:
        return "Duchess" if u.look.get("sex") == "F" else "Duke"
    if u.rank >= 5:
        return "Lady" if u.look.get("sex") == "F" else "Lord"
    return "Captain"

def pick_army_commander(b, A):
    old = A.get("cmdr")
    if old is not None:
        old.acmd = False
    cand = [s["leader"] for s in A["regs"] if s.get("leader") is not None and s["leader"].alive
            and s["leader"].state != "rout"]
    if not cand:
        cand = [u for s in A["regs"] for u in reg_alive(s)]
    if not cand:
        A["cmdr"] = None
        A["cname"] = "(none)"
        return
    u = max(cand, key=leader_score)
    u.acmd = True
    A["cmdr"] = u
    A["cname"] = "%s %s" % (commander_title(u), u.name.split(" ")[0])
    A["tr"]["lead"] = clamp(A["tr"]["lead"] + 0.02 * (u.rank - 4), 0.1, 0.98)

def army_of_unit(b, u):
    for A in b["armies"][u.side]:
        if A["cmdr"] is u:
            return A
    return None

def ev_log(b, side, text):
    ev = b.setdefault("events", [])
    ev.append((b["t"], side, text))
    del ev[:-40]

def init_regiments(b):
    if "armies" in b:
        return
    b["armies"] = {"player": [], "enemy": []}
    b["sup_tr"] = {"player": supreme_traits(b, "player"), "enemy": supreme_traits(b, "enemy")}
    b["mev"] = []                                    # morale events: (t, x, y, side, magnitude)
    b["rt"] = {"mor": 0.0, "cmd": 0.0, "think": 0.0, "reflow": 0.0}
    b["cmdui"] = {"open": False, "sel": None, "scroll": 0, "tgt": 0}
    b["rstats"] = {}
    for side in ("player", "enemy"):
        regs = regs_of(b, side)
        for sq in regs:
            sq.setdefault("dep", {"pos": "CENTER", "form": "LINE", "wid": 2})
            sq["mor"] = clamp(52.0 + 4.0 * sq["disc"], 50.0, 92.0)
            sq["imp"] = 0.0
            sq["start0"] = max(1, sq["start"])
            sq["dead"] = 0
            sq["rallied"] = 0
            sq["cmd"] = None
            sq["manual"] = False
            sq["defm"] = sq["defr"] = 1.0
            sq["recent"] = []
        n = sum(len(reg_alive(s)) for s in regs)
        tr = b["sup_tr"][side]
        big = n >= BIG_MIN and len(regs) >= 3 and not (side == "player" and b.get("convoy_pos"))
        if big:
            auto_specs(b, side, dict(tr, cau=1.0 - tr["agg"]))
            deploy_commit(b, side)
        else:
            for sq in regs:
                reg_defmods(sq)
        assign_armies(b, side)
    b["big"] = {s: (sum(len(reg_alive(q)) for q in regs_of(b, s)) >= BIG_MIN and len(regs_of(b, s)) >= 3
                    and not (s == "player" and b.get("convoy_pos"))) for s in ("player", "enemy")}

_assign_leaders_074 = assign_leaders

def assign_leaders(b):
    _assign_leaders_074(b)
    if "armies" not in b:
        init_regiments(b)

# -------------------- 0.7.4: BATTLE ENGINE, PART B: morale, command, tactical AI --------------------

CMD_BASE = {"HOLD": "HOLD", "ADVANCE": "ADVANCE", "ATTACK": "ADVANCE", "DEFEND": "SHIELD WALL", "FLANK": "FLANK",
            "REINFORCE": "ADVANCE", "RESERVE": "HOLD", "WITHDRAW": "RETREAT", "PURSUE": "CHARGE", "REGROUP": "HOLD"}
CMD_NAMES = ("HOLD", "ADVANCE", "ATTACK", "DEFEND", "FLANK", "REINFORCE", "RESERVE", "WITHDRAW", "PURSUE", "REGROUP")
CMD_HELP = {"HOLD": "Stand where you are", "ADVANCE": "March on the enemy", "ATTACK": "Strike a chosen enemy regiment",
            "DEFEND": "Shields up, keep the line", "FLANK": "Swing round the enemy", "REINFORCE": "Go to a friendly regiment",
            "RESERVE": "Stay behind the line", "WITHDRAW": "Fall back to the rear", "PURSUE": "Run down the broken",
            "REGROUP": "Reform the ranks"}

def ensure_reg(b, sq):
    if "mor" in sq:
        return
    sq.setdefault("dep", {"pos": "CENTER", "form": "LINE", "wid": 2})
    sq["mor"] = clamp(52.0 + 4.0 * sq["disc"], 50.0, 92.0)
    sq["imp"] = 0.0
    sq["start0"] = max(1, sq["start"])
    sq["dead"] = 0
    sq["rallied"] = 0
    sq["cmd"] = None
    sq["manual"] = False
    sq["defm"] = sq["defr"] = 1.0
    sq["recent"] = []
    sq.setdefault("label", sq["kind"] + (" (relief)" if sq.get("backup") else ""))
    if "army" not in sq:
        arm = b["armies"][sq["side"]]
        if arm:
            sq["army"] = arm[0]
            arm[0]["regs"].append(sq)

def foe_side_of(side):
    return "enemy" if side == "player" else "player"

def reg_center(sq):
    us = reg_alive(sq)
    if not us:
        return None
    n = len(us)
    return sum(u.x for u in us) / n, sum(u.y for u in us) / n

def mor_impulse(b, side, x, y, mag, radius=330.0, only=None):
    for sq in b["squads"][side].values():
        ensure_reg(b, sq)
        if sq["routed"]:
            continue
        if x is None:
            f = 1.0
        else:
            c = reg_center(sq)
            if c is None:
                continue
            dd = math.hypot(c[0] - x, c[1] - y)
            if dd > radius:
                continue
            f = 1.0 - dd / radius
        sq["imp"] += mag * f

# ---- orders and commands

def cmd_base(sq):
    c = sq.get("cmd")
    if not c:
        return None
    base = CMD_BASE[c["name"]]
    if c["name"] == "DEFEND" and sq["kind"] in ("Archers", "Cavalry"):
        base = "HOLD"
    if c["name"] in ("ATTACK", "PURSUE") and sq["kind"] == "Cavalry":
        base = "CHARGE"
    if c["name"] == "REINFORCE" and sq["kind"] == "Cavalry":
        base = "CHARGE"
    return base

def give_cmd(b, sq, name, tgt=None, ttl=None, src="ai"):
    ensure_reg(b, sq)
    if sq["routed"]:
        return False
    c = sq.get("cmd")
    if c and c["name"] == name and c["tgt"] is tgt:
        c["ttl"] = ttl
        return False
    sq["cmd"] = {"name": name, "tgt": tgt, "ttl": ttl, "src": src, "t0": b["t"], "pt": None}
    if name == "WITHDRAW":
        d = 1 if sq["side"] == "player" else -1
        sq["wpt"] = (clamp(sq["ax"] - d * 300.0, 40, WORLD_W - 40), sq["ay"])
        sq["ax"], sq["ay"] = sq["wpt"]
    base = cmd_base(sq)
    if base and sq["order"] != base:
        issue_order(b, sq["side"], sq, base)
    if name in ("HOLD", "DEFEND", "RESERVE", "REGROUP") and sq["order"] in ("HOLD", "SHIELD WALL"):
        form_hold(b, sq)
    return True

_order_delay_074 = order_delay

def order_delay(b, sq):
    dl = _order_delay_074(b, sq)
    if "armies" not in b:
        return dl
    A = sq.get("army")
    cm = A["cmdr"] if A else None
    if cm is None or not cm.alive:
        cm = b["cmd"][sq["side"]].get("Commander")
    c = reg_center(sq)
    if c is not None and cm is not None and cm.alive:
        dl += min(3.0, math.hypot(cm.x - c[0], cm.y - c[1]) / 650.0)
    if A and A["down_t"] > 0:
        dl *= 1.8
    return dl

_desired_order_074b = desired_order

def desired_order(b, side, sq, T, ratio, foes, foe_sqs):
    base = cmd_base(sq) if "armies" in b else None
    if base:
        return base
    if sq.get("backup") or "armies" not in b:
        return _desired_order_074b(b, side, sq, T, ratio, foes, foe_sqs)
    o = _desired_order_074b(b, side, sq, T, ratio, foes, foe_sqs)
    ensure_reg(b, sq)
    # a commander does not send a broken-spirited regiment in; a keen one does not leave a wing standing idle
    if o in ("ADVANCE", "CHARGE") and sq["mor"] + sq["imp"] < 30 and sq["army"]["tr"]["cau"] > 0.5:
        return "HOLD"
    return o

_pick_target_074 = pick_target

def pick_target(u, foes):
    sq = u.sq
    c = sq.get("cmd") if sq is not None else None
    if c and c["tgt"] is not None and c["name"] in ("ATTACK", "FLANK"):
        tl = [f for f in c["tgt"]["units"] if f.alive and f.state != "rout" and not f.support]
        if tl:
            return _pick_target_074(u, tl)
    return _pick_target_074(u, foes)

def player_order(b, sq, name, tgt=None):
    sq["own_order"] = True
    sq["manual"] = True
    give_cmd(b, sq, name, tgt, None, "player")
    ev_log(b, "player", "%s: %s%s" % (reg_name(sq), name, (" -> " + reg_name(tgt)) if tgt else ""))

def army_order(b, A, name):
    for sq in A["regs"]:
        if sq.get("own_order") or sq["routed"]:
            continue
        tgt = None
        if name in ("ATTACK",):
            tgt = nearest_foe_reg(b, sq)
            if tgt is None:
                continue
        elif name == "REINFORCE":
            tgt = weakest_friend(b, sq)
            if tgt is None:
                continue
        sq["manual"] = True
        give_cmd(b, sq, name, tgt, None, "player")
    ev_log(b, "player", "%s: %s" % (A["name"], name))

def release_auto(b, side):
    for sq in b["squads"][side].values():
        sq["own_order"] = False
        sq["manual"] = False
        if sq.get("cmd") and sq["cmd"]["src"] == "player":
            sq["cmd"] = None
    ev_log(b, side, "The commander resumes control.")

def nearest_foe_reg(b, sq):
    c = reg_center(sq)
    if c is None:
        return None
    best, bd = None, 9e18
    for f in b["squads"][foe_side_of(sq["side"])].values():
        if f["routed"] or f.get("backup") and False:
            continue
        fc = reg_center(f)
        if fc is None:
            continue
        dd = (fc[0] - c[0]) ** 2 + (fc[1] - c[1]) ** 2
        if dd < bd:
            best, bd = f, dd
    return best

def weakest_friend(b, sq):
    best, bs = None, 9e18
    for f in b["squads"][sq["side"]].values():
        if f is sq or f["routed"] or not reg_alive(f):
            continue
        ensure_reg(b, f)
        s = f["mor"] + f["imp"] + 40.0 * len(reg_alive(f)) / float(max(1, f["start0"]))
        if s < bs:
            best, bs = f, s
    return best

# ---- morale

def build_foe_grid(b):
    g = {"player": {}, "enemy": {}}
    for u in b["units"]:
        if u.alive and not u.support and u.state != "rout":
            g[u.side].setdefault((int(u.x) // 60, int(u.y) // 60), []).append(u)
    return g

def contacts(grid, sq, d, sample=10):
    us = reg_alive(sq)
    if not us:
        return 0, 0, 0
    step = max(1, len(us) // sample)
    front = rear = 0
    fg = grid[foe_side_of(sq["side"])]
    for u in us[::step]:
        cx, cy = int(u.x) // 60, int(u.y) // 60
        hit_f = hit_r = False
        for ix in (cx - 1, cx, cx + 1):
            for iy in (cy - 1, cy, cy + 1):
                for f in fg.get((ix, iy), ()):
                    dx, dy = f.x - u.x, f.y - u.y
                    if dx * dx + dy * dy < 1900:                         # within ~43 px
                        if dx * d < -8:
                            hit_r = True
                        else:
                            hit_f = True
        front += hit_f
        rear += hit_r
    return front, rear, len(us[::step])

def break_reg(b, sq, why):
    if sq["routed"]:
        return
    sq["routed"] = True
    sq["rout_t"] = b["t"]
    sq["cmd"] = None
    side = sq["side"]
    for u in sq["units"]:
        if u.alive and u.state != "rout":
            u.state = "rout"
    c = reg_center_any(sq)
    mor_impulse(b, side, c[0], c[1], -12.0, 300.0)
    mor_impulse(b, foe_side_of(side), c[0], c[1], 6.0, 300.0)
    A = sq.get("army")
    if A:
        A["imp"] -= 4.0
    ev_log(b, side, "%s breaks (%s)!" % (reg_name(sq), why))
    if side == "player" and not b.get("headless") and not mute_sim:
        notify("Your %s break and flee!" % reg_name(sq).lower(), 3.5)

def reg_center_any(sq):
    us = [u for u in sq["units"] if u.alive and not u.support]
    if not us:
        return (sq["ax"], sq["ay"])
    return (sum(u.x for u in us) / len(us), sum(u.y for u in us) / len(us))

def try_rally(b, sq, grid):
    t = b["t"]
    if t - sq.get("rout_t", t) < 5.0:
        return
    maxr = 1 + (1 if sq["disc"] >= 7 else 0)
    if sq["rallied"] >= maxr:
        return
    us = [u for u in sq["units"] if u.alive and not u.support and u.state == "rout"]
    if len(us) < max(4, 0.3 * sq["start0"]):
        return
    cx = sum(u.x for u in us) / len(us)
    cy = sum(u.y for u in us) / len(us)
    cell = (int(cx) // 60, int(cy) // 60)
    fg = grid[foe_side_of(sq["side"])]
    for ix in range(cell[0] - 3, cell[0] + 4):
        for iy in range(cell[1] - 3, cell[1] + 4):
            if fg.get((ix, iy)):
                return                                              # the enemy is too close to turn round
    A = sq.get("army")
    score = 0.12 + sq["disc"] / 25.0
    if A:
        score += A["mor"] / 400.0
        if A["cmdr"] is not None and A["cmdr"].alive and A["cmdr"].state != "rout" \
                and math.hypot(A["cmdr"].x - cx, A["cmdr"].y - cy) < 420:
            score += 0.35 * A["tr"]["lead"] + 0.12
    sc = b["cmd"][sq["side"]].get("Commander")
    if sc is not None and sc.alive and math.hypot(sc.x - cx, sc.y - cy) < 420:
        score += 0.15
    if random.random() > min(0.7, score) * 0.5:
        return
    sq["routed"] = False
    sq["rallied"] += 1
    for u in us:
        u.state = "fight"
        u.hold = None
        u.target = None
    sq["mor"] = 40.0
    sq["imp"] = 0.0
    sq["ax"] = clamp(cx, 40, WORLD_W - 40)
    sq["ay"] = cy
    sq["cmd"] = {"name": "REGROUP", "tgt": None, "ttl": 9.0, "src": "ai", "t0": t, "pt": None}
    sq["order"] = "HOLD"
    for u in us:
        u.hold = (u.x, u.y)
    mor_impulse(b, sq["side"], cx, cy, 8.0, 300.0)
    ev_log(b, sq["side"], "%s rallies!" % reg_name(sq))
    if sq["side"] == "player" and not b.get("headless") and not mute_sim:
        notify("%s rally!" % reg_name(sq), 3.0)

def update_morale(b, dt):
    t = b["t"]
    if t < DEPLOY_TIME + 1.0:
        return
    grid = build_foe_grid(b)
    for side in ("player", "enemy"):
        d = 1 if side == "player" else -1
        sup = b["cmd"][side].get("Commander")
        sup_ok = sup is not None and sup.alive
        for sq in b["squads"][side].values():
            ensure_reg(b, sq)
            if sq["routed"]:
                try_rally(b, sq, grid)
                continue
            us = reg_alive(sq)
            if not us:
                continue
            rec = sq["recent"]
            while rec and t - rec[0] > 8.0:
                rec.pop(0)
            idx = int(clamp(round(sq["disc"]) - 1, 0, 9))
            bp = DISC_BREAK[idx] or 1.05
            dead = sq["dead"] / float(sq["start0"])
            cas = 44.0 * (dead / bp) ** 1.1 if dead > 0 else 0.0
            recent = clamp(len(rec) / max(8.0, 0.1 * sq["start0"]) * 9.0, 0.0, 12.0)
            stam = sum(u.stam for u in us) / len(us)
            fat = (40.0 - stam) * 0.3 if stam < 40 else 0.0
            fr, rr, ns = contacts(grid, sq, d)
            flank = sur = 0.0
            if ns and fr + rr >= 3:
                rear_f = rr / float(max(1, fr + rr))
                if rear_f > 0.3:
                    flank = 14.0 * min(1.0, rear_f * 1.6)
                    if sq["dep"]["form"] == "SQUARE":
                        flank *= 0.4
                    if fr > 0 and rear_f > 0.3 and fr / float(max(1, fr + rr)) > 0.3:
                        sur = 16.0
                    if sq["manual"] or True:
                        sq["flank_t"] = t
            top = max(u.rank for u in us)
            lead = (4.0 if sq.get("leader") is not None and sq["leader"].alive else 0.0) + (6.0 if top >= 8 else 3.0 if top >= 7 else 0.0)
            A = sq.get("army")
            if A:
                if A["cmdr"] is not None and A["cmdr"].alive:
                    lead += 5.0 * A["tr"]["lead"]
                elif A["down_t"] > 0:
                    lead -= 6.0
            lead += 4.0 if sup_ok else (-4.0 if b["fallen"][side] and not b["repl_done"][side] else 0.0)
            defend = 5.0 if (sq["order"] in ("HOLD", "SHIELD WALL") and fr >= 2 and len(rec) < 3) else 0.0
            fresh = 6.0 if t - sq.get("fresh_t", -99.0) < 9.0 else 0.0
            base = 72.0 + 1.5 * (sq["disc"] - 5.0) + 0.1 * (b["sup_tr"][side]["dis"] * 100 - 50) * 0.0
            tgt = clamp(base - cas - recent - fat - flank - sur + lead + defend + fresh, 0.0, 100.0)
            sq["mor"] += (tgt - sq["mor"]) * min(1.0, dt * 0.4)
            sq["imp"] *= math.exp(-dt / 10.0)
            sq["eff"] = clamp(sq["mor"] + sq["imp"], 0.0, 100.0)
            if sq["eff"] <= 17.0 and sq["start0"] >= 2 and t > DEPLOY_TIME + 3.0:
                why = "flanked" if flank > 8 else "heavy losses" if dead > 0.35 * bp else "shaken"
                break_reg(b, sq, why)
    # army morale and collapse
    for side in ("player", "enemy"):
        for A in b["armies"][side]:
            wsum = msum = 0.0
            for sq in A["regs"]:
                if "mor" not in sq:
                    continue
                n = len(reg_alive(sq))
                if sq["routed"]:
                    wsum += 0.25 * sq["start0"]
                    msum += 0.25 * sq["start0"] * 5.0
                elif n:
                    wsum += n
                    msum += n * sq.get("eff", sq["mor"])
            A["imp"] *= math.exp(-dt / 12.0)
            m = (msum / wsum if wsum else 0.0) + A["imp"]
            if A["down_t"] > 0:
                m -= 10.0
            A["mor"] = clamp(m, 0.0, 100.0)
            alive = [s for s in A["regs"] if not s["routed"] and reg_alive(s)]
            if alive and A["mor"] <= 11.0 and t > DEPLOY_TIME + 8.0 and not A.get("broken"):
                A["broken"] = True
                ev_log(b, side, "%s collapses!" % A["name"])
                for sq in alive:
                    break_reg(b, sq, "the army breaks")

def check_squad_breaks(b):
    return                                         # morale now decides (update_morale)

# ---- casualties and commanders falling

_kill_074 = kill

def kill(u, b, killer=None):
    _kill_074(u, b, killer)
    if "armies" not in b:
        return
    sq = u.sq
    if u.support:
        if u.kind == "Commander" and not getattr(u, "deputy", False):
            mor_impulse(b, u.side, None, None, -14.0)
            ev_log(b, u.side, "The commander has fallen!")
        return
    if sq is not None:
        ensure_reg(b, sq)
        sq["dead"] += 1
        sq["recent"].append(b["t"])
        if getattr(u, "acmd", False):
            A = army_of_unit(b, u)
            if A is not None:
                A["down_t"] = 12.0
                A["imp"] -= 10.0
                mor_impulse(b, u.side, u.x, u.y, -8.0, 420.0)
                ev_log(b, u.side, "%s has fallen!" % A["cname"])

_hit_074 = hit

def hit(target, dmg, attacker, b, ranged=False, charge=False):
    sq = target.sq
    if sq is not None and "defm" in sq:
        dmg *= sq["defr"] if ranged else sq["defm"]
        if not ranged and (attacker.x - target.x) * target.face < -8.0 and sq["dep"]["form"] != "SQUARE":
            dmg *= 1.25                                              # struck in the flank or rear
    if charge:
        asq = attacker.sq
        if asq is not None and asq.get("dep") and asq["dep"]["form"] == "WEDGE":
            dmg *= 1.12
    return _hit_074(target, dmg, attacker, b, ranged, charge)

# ---- steering (an updated update_formations that understands REINFORCE, ATTACK and rear lines)

def cmd_point(b, sq):
    c = sq.get("cmd")
    if not c or c["tgt"] is None:
        return None
    if c["name"] in ("REINFORCE", "ATTACK"):
        cc = reg_center(c["tgt"])
        return cc
    return None

def update_formations(b, dt):
    t = b["t"]
    if t < DEPLOY_TIME:
        return
    for side in ("player", "enemy"):
        foe_side = "enemy" if side == "player" else "player"
        foes = [u for u in b["units"] if u.side == foe_side and u.alive
                and u.state != "rout" and not u.support]
        if not foes:
            continue
        d = 1 if side == "player" else -1
        for sq in b["squads"][side].values():
            if not sq["form"] or sq["routed"]:
                continue
            alive = [u for u in sq["units"] if u.alive and u.state != "rout"]
            if not alive:
                continue
            order = sq["order"]
            if order not in ("ADVANCE", "CHARGE", "FLANK"):
                continue
            ax, ay = sq["ax"], sq["ay"]
            lag = sum(math.hypot(u.x - (ax + u.off[0]), u.y - (ay + u.off[1]))
                      for u in alive) / len(alive)
            bd, best = 9e18, None
            for f in foes:
                dd = (f.x - ax) ** 2 + (f.y - ay) ** 2
                if dd < bd:
                    bd, best = dd, f
            dist = math.sqrt(bd)
            pt = cmd_point(b, sq)
            stop = 70.0 if sq["kind"] != "Archers" else UNIT_STATS["Archers"]["range"] * 0.8
            v = sq["speed"] * (1.25 if order == "CHARGE" else 0.85)
            if lag > 35:
                v *= 0.3
            if pt is None and sq["kind"] == "Spearmen" and t < SPEAR_HOLD and order == "ADVANCE" and dist > 110:
                gx = sq["ax0"] + d * 55
                if (gx - ax) * d > 0:
                    sq["ax"] = ax + d * min(abs(gx - ax), v * 0.7 * dt)
                continue
            if pt is not None and dist > 36.0:
                dx, dy = pt[0] - ax, pt[1] - ay
                dd = math.hypot(dx, dy)
                if dd > 40.0:
                    sq["ax"] = clamp(ax + dx / dd * v * dt, 10, WORLD_W - 10)
                    sq["ay"] = clamp(ay + dy / dd * v * dt, 10, WORLD_H - 10)
                continue
            if dist > stop:
                vx, vy = (best.x - ax) / dist, 0.6 * (best.y - ay) / dist
                n = math.hypot(vx, vy) or 1.0
                sq["ax"] = clamp(ax + vx / n * v * dt, 10, WORLD_W - 10)
                sq["ay"] = clamp(ay + vy / n * v * dt, 10, WORLD_H - 10)

# ---- running the commands, reserves, gap-closing

def update_cmds(b, dt):
    t = b["t"]
    for side in ("player", "enemy"):
        for sq in b["squads"][side].values():
            ensure_reg(b, sq)
            c = sq.get("cmd")
            if not c:
                continue
            if sq["routed"]:
                sq["cmd"] = None
                continue
            if c["ttl"] is not None:
                c["ttl"] -= dt
                if c["ttl"] <= 0:
                    sq["cmd"] = None
                    continue
            nm = c["name"]
            if nm in ("ATTACK", "FLANK", "REINFORCE") and c["tgt"] is not None:
                if c["tgt"]["routed"] or not reg_alive(c["tgt"]):
                    sq["cmd"] = None
                    continue
            if nm == "REINFORCE":
                cc, mc = reg_center(c["tgt"]), reg_center(sq)
                if cc and mc and math.hypot(cc[0] - mc[0], cc[1] - mc[1]) < 120:
                    sq["fresh_t"] = t
                    c["tgt"]["fresh_t"] = t
                    mor_impulse(b, side, cc[0], cc[1], 7.0, 260.0)
                    ev_log(b, side, "%s joins the fight beside %s." % (reg_name(sq), reg_name(c["tgt"])))
                    sq["cmd"] = None
                    sq["dep"]["pos"] = "CENTER" if sq["dep"]["pos"] == "RESERVE" else sq["dep"]["pos"]
                    issue_order(b, side, sq, "CHARGE" if sq["kind"] == "Cavalry" else "ADVANCE")
            elif nm == "WITHDRAW":
                mc = reg_center(sq)
                if mc and sq.get("wpt") and math.hypot(mc[0] - sq["wpt"][0], mc[1] - sq["wpt"][1]) < 70:
                    sq["cmd"] = {"name": "REGROUP", "tgt": None, "ttl": 10.0, "src": c["src"], "t0": t, "pt": None}
                    issue_order(b, side, sq, "HOLD")
                    sq["mor"] = min(100.0, sq["mor"] + 8.0)
            elif nm == "PURSUE":
                fs = b["squads"][foe_side_of(side)]
                if not any(f["routed"] and any(u.alive for u in f["units"]) for f in fs.values()):
                    sq["cmd"] = None
            elif nm == "REGROUP":
                sq["mor"] = min(100.0, sq["mor"] + 2.0 * dt)

def reflow(b, sq):
    us = reg_alive(sq)
    if len(us) < 4 or not sq.get("slots") or not sq["form"]:
        return
    d = 1 if sq["side"] == "player" else -1
    slots = sq["slots"][:len(us)] if len(sq["slots"]) >= len(us) else None
    if slots is None:
        return
    # soldiers keep their order but step up into gaps; rested men swap forward with tired men
    us.sort(key=lambda u: ((0 if u is sq.get("leader") else 1), -(u.off[0] * d), u.off[1]))
    order = sorted(range(len(slots)), key=lambda i: (-(slots[i][0] * d), abs(slots[i][1])))
    for u, i in zip(us, order):
        u.off = (slots[i][0], slots[i][1])
    front = us[:max(1, len(us) // 4)]
    rear = us[-max(1, len(us) // 4):]
    swaps = 0
    for f in front:
        if swaps >= 3:
            break
        if f.stam < 30 and f is not sq.get("leader"):
            r = max(rear, key=lambda q: q.stam)
            if r.stam > 70:
                f.off, r.off = r.off, f.off
                swaps += 1
    if swaps:
        sq["rot_t"] = b["t"]

# ---- the commander's mind

def scan_side(b, side):
    out = []
    for sq in b["squads"][side].values():
        ensure_reg(b, sq)
        us = reg_alive(sq)
        if not us and not sq["routed"]:
            continue
        c = reg_center(sq) if us else reg_center_any(sq)
        out.append({"sq": sq, "n": len(us), "x": c[0], "y": c[1], "routed": sq["routed"],
                    "eff": sq.get("eff", sq["mor"]), "form": sq["dep"]["form"], "wid": sq["dep"]["wid"],
                    "kind": sq["kind"], "res": sq["dep"]["pos"] == "RESERVE"})
    return out

def army_think(b, side):
    t = b["t"]
    if t < DEPLOY_TIME + 2.0:
        return
    d = 1 if side == "player" else -1
    mine = scan_side(b, side)
    foes = scan_side(b, foe_side_of(side))
    flive = [f for f in foes if not f["routed"] and f["n"]]
    mlive = [m for m in mine if not m["routed"] and m["n"]]
    if not flive or not mlive:
        return
    my_n = sum(m["n"] for m in mlive)
    foe_n = sum(f["n"] for f in flive)
    ratio = my_n / float(max(1, foe_n))
    fmelee = [f for f in flive if f["kind"] in ("Infantry", "Spearmen")]
    for A in b["armies"][side]:
        if A["down_t"] > 0 or A.get("broken"):
            continue
        tr = A["tr"]
        regs = [m for m in mlive if m["sq"].get("army") is A]
        if not regs:
            continue
        free = lambda m: (not m["sq"].get("own_order")) and (m["sq"]["cmd"] is None or m["sq"]["cmd"]["src"] == "ai"
                                                           and m["sq"]["cmd"]["name"] in ("RESERVE",))
        notice = 0.5 + 0.45 * tr["int"]
        budget = 2 if tr["ini"] < 0.6 else 3
        # 1. reserves go where the line is weakest
        for m in [r for r in regs if r["res"] and free(r)]:
            hurt = [x for x in mlive if not x["res"] and x["sq"]["dead"] > 0.28 * x["sq"]["start0"] or
                    (not x["res"] and x["eff"] < 50 and x["n"])]
            desperate = ratio < 0.75 and t > 40
            if hurt and t > 15 and random.random() < notice:
                tg = min(hurt, key=lambda x: x["eff"])
                if give_cmd(b, m["sq"], "REINFORCE", tg["sq"], 14.0):
                    ev_log(b, side, "%s sends %s to reinforce %s." % (A["name"], reg_name(m["sq"]), reg_name(tg["sq"])))
                    budget -= 1
            elif desperate and give_cmd(b, m["sq"], "ADVANCE", None, 12.0):
                budget -= 1
            elif m["sq"]["cmd"] is None:
                give_cmd(b, m["sq"], "RESERVE", None, None)
        if budget <= 0:
            continue
        # 2. the enemy line is stretched thin somewhere: hit it there with force
        weak = None
        for f in fmelee:
            thin = f["n"] / float(max(1.0, WIDS[f["wid"] - 1][1])) * 100.0
            if f["wid"] >= 3 or thin < 14:
                if weak is None or thin < weak[0]:
                    weak = (thin, f)
        if weak and random.random() < notice * (0.5 + tr["agg"] * 0.6) and ratio > 0.5:
            f = weak[1]
            hitters = sorted([m for m in regs if m["kind"] in ("Infantry", "Spearmen") and not m["res"] and free(m)],
                             key=lambda m: math.hypot(m["x"] - f["x"], m["y"] - f["y"]))[:2]
            for m in hitters:
                if give_cmd(b, m["sq"], "ATTACK", f["sq"], 22.0):
                    ev_log(b, side, "%s masses against the thin %s." % (A["name"], reg_name(f["sq"])))
                    budget -= 1
        # 3. horse look for a flank
        for m in [r for r in regs if r["kind"] == "Cavalry" and free(r) and not r["res"]]:
            if budget <= 0:
                break
            if random.random() > notice * (0.35 + tr["agg"] * 0.7):
                continue
            cands = []
            for f in flive:
                if f["kind"] == "Cavalry":
                    continue
                lat_open = True
                for g in flive:
                    if g is not f and g["kind"] in ("Spearmen",) and abs(g["y"] - f["y"]) < 110 and abs(g["x"] - f["x"]) < 120:
                        lat_open = False
                end_of_line = f["y"] == min(x["y"] for x in flive) or f["y"] == max(x["y"] for x in flive)
                sc = (2.0 if f["kind"] == "Archers" else 1.0) + (1.5 if end_of_line else 0.0) + (1.0 if f["form"] == "DEEP" else 0.0)
                sc += (1.0 if lat_open else -1.0) - f["eff"] / 120.0
                cands.append((sc, f))
            if cands:
                f = max(cands, key=lambda c: c[0])[1]
                if random.random() < (1.0 - (1.0 - tr["int"]) * 0.4):
                    if give_cmd(b, m["sq"], "FLANK", f["sq"], 30.0):
                        ev_log(b, side, "%s rides for %s." % (reg_name(m["sq"]), reg_name(f["sq"])))
                        budget -= 1
        # 4. enemy horse swing round our flank: spears turn, reserve moves up, bowmen shoot it
        for f in [x for x in flive if x["kind"] == "Cavalry"]:
            near = [m for m in regs if abs(m["x"] - f["x"]) < 330 and abs(m["y"] - f["y"]) < 260 and not m["res"]]
            if not near or random.random() > notice:
                continue
            sp = [m for m in near if m["kind"] == "Spearmen" and free(m)]
            for m in sp[:1]:
                if give_cmd(b, m["sq"], "DEFEND", None, 14.0):
                    ev_log(b, side, "%s braces against horse." % reg_name(m["sq"]))
            for m in [x for x in regs if x["kind"] == "Archers" and free(x) and abs(x["x"] - f["x"]) < 420][:1]:
                give_cmd(b, m["sq"], "ATTACK", f["sq"], 10.0)
            for m in [x for x in mlive if x["res"] and free(x)][:1]:
                give_cmd(b, m["sq"], "REINFORCE", near[0]["sq"], 12.0)
        # 5. deep columns are shot and flanked
        for f in [x for x in flive if x["form"] == "DEEP" and x["kind"] != "Cavalry"][:1]:
            if random.random() < notice * 0.6:
                for m in [x for x in regs if x["kind"] == "Archers" and free(x)][:1]:
                    give_cmd(b, m["sq"], "ATTACK", f["sq"], 14.0)
        # 6. a retreat that is not a rout is a trick: do not run after it
        for f in flive:
            fo = f["sq"]["order"]
            if t - A.get("feint_t", -99.0) > 25.0 and (fo == "RETREAT" or (f["sq"].get("cmd") and f["sq"]["cmd"]["name"] == "WITHDRAW")) and f["eff"] > 50:
                A["feint_t"] = t
                if random.random() < tr["int"] * 0.8 + 0.1:
                    for m in regs:
                        if free(m) and m["kind"] != "Archers":
                            if math.hypot(m["x"] - f["x"], m["y"] - f["y"]) < 360:
                                give_cmd(b, m["sq"], "HOLD", None, 8.0)
                    ev_log(b, side, "%s will not follow the feigned retreat." % A["name"])
                    break
        # 7. a broken enemy is ridden down
        broken = [f for f in foes if f["routed"]]
        if broken:
            for m in [x for x in regs if x["kind"] == "Cavalry" and free(x)]:
                give_cmd(b, m["sq"], "PURSUE", None, 12.0)
        # 8. a shaken regiment falls back and is replaced
        for m in regs:
            if m["eff"] < 36 and free(m) and tr["cau"] > 0.45 and m["n"] > 8 and not m["res"]:
                if give_cmd(b, m["sq"], "WITHDRAW", None, 16.0):
                    ev_log(b, side, "%s pulls back to reform." % reg_name(m["sq"]))
        # 9. aggressive commanders do not leave wings idle once the lines are close
        if t > 12 and tr["agg"] > 0.6:
            for m in regs:
                if free(m) and m["sq"]["order"] == "HOLD" and not m["res"] and m["sq"]["cmd"] is None and m["kind"] != "Archers":
                    nf = min(flive, key=lambda f: math.hypot(m["x"] - f["x"], m["y"] - f["y"]))
                    if math.hypot(m["x"] - nf["x"], m["y"] - nf["y"]) < 300 and ratio > 0.8:
                        give_cmd(b, m["sq"], "ADVANCE", None, 12.0)

# ---- the update hook

_battle_step_074 = battle_step

def battle_step(b, dt):
    _battle_step_074(b, dt)
    if "armies" not in b or b["over"]:
        return
    rt = b["rt"]
    rt["mor"] += dt
    rt["cmd"] += dt
    rt["think"] += dt
    rt["reflow"] += dt
    if rt["mor"] >= 0.33:
        update_morale(b, rt["mor"])
        rt["mor"] = 0.0
    if rt["cmd"] >= 0.25:
        update_cmds(b, rt["cmd"])
        rt["cmd"] = 0.0
    if rt["think"] >= 1.2:
        step = rt["think"]
        rt["think"] = 0.0
        for side in ("player", "enemy"):
            for A in b["armies"][side]:
                if A["down_t"] > 0:
                    A["down_t"] -= step
                    if A["down_t"] <= 0:
                        pick_army_commander(b, A)
                        if A["cmdr"] is not None:
                            ev_log(b, side, "%s takes command of the %s." % (A["cname"], A["name"].lower()))
                elif A["cmdr"] is None or not A["cmdr"].alive:
                    pick_army_commander(b, A)
            if side == "enemy" or not b.get("headless") or True:
                army_think(b, side)
    if rt["reflow"] >= 2.5:
        rt["reflow"] = 0.0
        t = b["t"]
        for side in ("player", "enemy"):
            for sq in b["squads"][side].values():
                if sq["routed"] or sq.get("backup") or "mor" not in sq:
                    continue
                n = len(reg_alive(sq))
                if n != sq.get("flow_n", -1):
                    if t - sq.get("reform_t", -99.0) > 4.0:
                        reflow(b, sq)
                    sq["flow_n"] = n

# -------------------- 0.7.4: BATTLE ENGINE, PART C: deployment screen, command panel, battle viewer --------------------

def uncap(b):
    """Bring the soldiers parked in the waves back onto the field so the deployment can place everyone."""
    W = b.get("wave") or {}
    for side, w in W.items():
        for u in w.get("res", []):
            u.alive = True
            u.state = "fight"
            u.sq["units"].append(u)
            u.sq["start"] += 1
            b["units"].append(u)
        w["res"] = []
    b["wave"] = {"player": {"res": [], "n": 1, "size": 0}, "enemy": {"res": [], "n": 1, "size": 0}}

def deploy_wanted(b):
    if b.get("spec") or PVP_OV is not None or b.get("convoy_pos") or b.get("headless"):
        return False
    if not b.get("big", {}).get("player"):
        return False
    return True

_start_battle_074 = start_battle

def start_battle(tx, ty, relief=False, scn=None, headless=False):
    global state
    r = _start_battle_074(tx, ty, relief, scn, headless)
    if headless:
        return r
    b = battle
    if b is None or state != "BATTLE" or "armies" not in b:
        return r
    try:
        if deploy_wanted(b):
            uncap(b)
            for s in ("player", "enemy"):
                deploy_commit(b, s)
            b["dp"] = {"scroll": 0, "sel": 0, "sig": None, "plans": None}
            state = "DEPLOY"
    except Exception:
        state = "BATTLE"
    return r

def dp_regs(b):
    return sorted(regs_of(b, "player", True), key=lambda s: (UNIT_ORDER.index(s["kind"]) if s["kind"] in UNIT_ORDER else 9, s["num"]))

def dp_begin():
    global state, battle_paused
    b = battle
    for s in ("player", "enemy"):
        deploy_commit(b, s)
        assign_armies(b, s)
    apply_field_cap(b)
    b["dp"] = None
    battle_paused = False
    state = "BATTLE"
    ev_log(b, "player", "The lines are drawn up. The battle begins.")

def dp_preview(b):
    dp = b["dp"]
    sig = tuple((s["dep"]["pos"], s["dep"]["form"], s["dep"]["wid"]) for s in dp_regs(b))
    if dp["sig"] != sig:
        dp["plans"] = deploy_plan(b, "player")
        dp["sig"] = sig
        dp["eplans"] = deploy_plan(b, "enemy")
    return dp["plans"], dp["eplans"]

def deploy_button(key):
    global state
    if key == "DP_START":
        dp_begin()
        return True
    if not key.startswith("DP_"):
        return False
    b = battle
    if b is None or not b.get("dp"):
        return False
    dp = b["dp"]
    regs = dp_regs(b)
    if key == "DP_AUTO":
        tr = b["sup_tr"]["player"]
        auto_specs(b, "player", dict(tr, cau=1.0 - tr["agg"]))
        dp["sig"] = None
        return True
    if key in ("DP_UP", "DP_DN"):
        dp["scroll"] = int(clamp(dp["scroll"] + (-1 if key == "DP_UP" else 1), 0, max(0, len(regs) - 7)))
        return True
    _p, what, i = key.split("_")
    i = int(i)
    if i >= len(regs):
        return True
    sq = regs[i]
    d = sq["dep"]
    dp["sel"] = i
    if what == "POS":
        d["pos"] = POSS[(POSS.index(d["pos"]) + 1) % len(POSS)]
    elif what == "FORM":
        ok = [f for f in FORMS if not (sq["kind"] == "Cavalry" and f == "SQUARE")]
        d["form"] = ok[(ok.index(d["form"]) + 1) % len(ok)] if d["form"] in ok else ok[0]
    elif what == "WID":
        d["wid"] = d["wid"] % 4 + 1
    dp["sig"] = None
    return True

def geom_ranks(g):
    return len(set(int(round(s[0])) for s in g["slots"])) or 1

KIND_COL = {"Infantry": (90, 140, 230), "Spearmen": (90, 200, 140), "Archers": (230, 200, 90), "Cavalry": (230, 130, 90)}

def draw_deploy():
    b = battle
    canvas.fill((24, 28, 24))
    if b is None or not b.get("dp"):
        return
    dp = b["dp"]
    draw_text("DEPLOYMENT", 14, 8, COLORS["gold"], TITLE)
    tr = b["sup_tr"]["player"]
    draw_text("Draw up your line. Regiments think, commanders decide, soldiers execute.", 14, 44, COLORS["grey"], TINY)
    regs = dp_regs(b)
    plans, eplans = dp_preview(b)
    # left: regiment rows
    px, py = 10, 66
    panel((px, py, 520, 330), (34, 38, 32))
    draw_text("REGIMENT", px + 8, py + 4, COLORS["gold"], TINY)
    draw_text("POSITION", px + 196, py + 4, COLORS["gold"], TINY)
    draw_text("FORMATION", px + 292, py + 4, COLORS["gold"], TINY)
    draw_text("WIDTH / RANKS", px + 396, py + 4, COLORS["gold"], TINY)
    vis = regs[dp["scroll"]:dp["scroll"] + 7]
    for k, sq in enumerate(vis):
        i = dp["scroll"] + k
        y = py + 22 + k * 42
        d = sq["dep"]
        if i == dp["sel"]:
            pygame.draw.rect(canvas, (60, 66, 52), (px + 4, y - 2, 512, 40), border_radius=5)
        pygame.draw.rect(canvas, KIND_COL.get(sq["kind"], (200, 200, 200)), (px + 8, y + 2, 6, 32))
        draw_text(reg_name(sq), px + 20, y, COLORS["white"], SMALL)
        draw_text("%d men" % len(reg_alive(sq)), px + 20, y + 20, COLORS["grey"], TINY)
        button("DP_POS_%d" % i, d["pos"], px + 190, y, 90, 34, f=TINY)
        button("DP_FORM_%d" % i, d["form"], px + 286, y, 96, 34, f=TINY)
        g = reg_geom(sq)
        button("DP_WID_%d" % i, "%s %d" % (WIDS[d["wid"] - 1][0].split()[0], geom_ranks(g)),
               px + 388, y, 124, 34, f=TINY)
    if len(regs) > 7:
        button("DP_UP", "^", px + 524, py, 36, 36)
        button("DP_DN", "v", px + 524, py + 294, 36, 36)
    # right: the field
    fx0, fy0, fw, fh = 574, 66, 376, 207
    sc = fw / float(WORLD_W)
    pygame.draw.rect(canvas, (70, 96, 56), (fx0, fy0, fw, fh))
    pygame.draw.rect(canvas, COLORS["gold"], (fx0, fy0, fw, fh), 2)
    for pl_list, col_dim in ((eplans, 0.8), (plans, 1.0)):
        for p in pl_list:
            xs = [h[0] for h in p["homes"]]
            ys = [h[1] for h in p["homes"]]
            c = KIND_COL.get(p["sq"]["kind"], (200, 200, 200))
            if pl_list is eplans:
                c = (int(c[0] * 0.5 + 120), int(c[1] * 0.35 + 40), int(c[2] * 0.35 + 40))
            r = pygame.Rect(int(fx0 + min(xs) * sc), int(fy0 + min(ys) * sc),
                            max(4, int((max(xs) - min(xs)) * sc) + 4), max(4, int((max(ys) - min(ys)) * sc) + 3))
            pygame.draw.rect(canvas, c, r, border_radius=2)
            pygame.draw.rect(canvas, (15, 15, 15), r, 1, border_radius=2)
    draw_text("You (left)", fx0 + 4, fy0 + fh + 2, COLORS["player"], TINY)
    draw_text("Enemy (right)", fx0 + fw - 86, fy0 + fh + 2, COLORS["enemy"], TINY)
    # info
    iy = fy0 + fh + 22
    n_p = sum(len(reg_alive(s)) for s in regs)
    n_e = sum(len(reg_alive(s)) for s in regs_of(b, "enemy", True))
    draw_text("Your army: %d soldiers in %d regiments" % (n_p, len(regs)), fx0, iy, COLORS["white"], TINY)
    draw_text("Enemy army: about %d soldiers in %d regiments" % (n_e, len(regs_of(b, "enemy", True))), fx0, iy + 16, COLORS["white"], TINY)
    draw_text("Your commander: boldness %d%%  caution %d%%" % (tr["agg"] * 100, tr["cau"] * 100), fx0, iy + 32, COLORS["grey"], TINY)
    draw_text("Wide lines cover more ground but break easier;", fx0, iy + 52, (200, 215, 170), TINY)
    draw_text("deep lines last longer; squares hold off horse;", fx0, iy + 66, (200, 215, 170), TINY)
    draw_text("wedges break lines; loose order dodges arrows.", fx0, iy + 80, (200, 215, 170), TINY)
    sel = regs[dp["sel"]] if dp["sel"] < len(regs) else None
    if sel:
        draw_text("Selected: " + reg_name(sel), 14, 404, COLORS["white"], SMALL)
        d = sel["dep"]
        g = reg_geom(sel)
        draw_text("%s, %s: front %d m, %d ranks" % (d["form"].title(), WIDS[d["wid"] - 1][0].title(),
                                                   int(g["w"] / 3.0), geom_ranks(g)), 14, 426, COLORS["grey"], TINY)
        draw_text(DEP_TIPS.get(d["form"], ""), 14, 442, (200, 215, 170), TINY)
    button("DP_AUTO", "AUTO DEPLOY", 14, 540, 170, 48)
    button("DP_START", "BEGIN THE BATTLE", 700, 540, 250, 48, COLORS["green"] if "green" in COLORS else None)

DEP_TIPS = {"LINE": "LINE: balanced frontage. Front ranks take the blows, rear ranks step up.",
            "DEEP": "DEEP: narrow but lasting. Hard to break, offers its flanks.",
            "SQUARE": "SQUARE: no flank to turn. Slow to move. Strong against horse.",
            "WEDGE": "WEDGE: hits hard on the charge, thin on the sides.",
            "LOOSE": "LOOSE: spread out. Few arrow losses, weak in melee."}

# ---- command panel

def cm_regs(b):
    return sorted([s for s in b["squads"]["player"].values() if (reg_alive(s) or s["routed"])],
                  key=lambda s: (s.get("army", {}).get("id", 0) if s.get("army") else 0,
                                 UNIT_ORDER.index(s["kind"]) if s["kind"] in UNIT_ORDER else 9, s["num"]))

def cm_target_list(b, sq, name):
    if name == "REINFORCE":
        return [s for s in b["squads"]["player"].values() if s is not sq and not s["routed"] and reg_alive(s)]
    return [s for s in b["squads"]["enemy"].values() if not s["routed"] and reg_alive(s)]

def cm_tgt(b, sq, name):
    ui = b["cmdui"]
    L = cm_target_list(b, sq, name)
    if not L:
        return None
    if ui["tgt"] >= len(L):
        ui["tgt"] = 0
    return L[ui["tgt"]]

def cmd_panel_button(key):
    b = battle
    if b is None or "cmdui" not in b:
        return False
    ui = b["cmdui"]
    if key == "B_CMD":
        ui["open"] = not ui["open"]
        return True
    if not key.startswith("CM_"):
        return False
    regs = cm_regs(b)
    if key == "CM_CLOSE":
        ui["open"] = False
    elif key == "CM_AUTO":
        release_auto(b, "player")
    elif key in ("CM_UP", "CM_DN"):
        ui["scroll"] = int(clamp(ui["scroll"] + (-1 if key == "CM_UP" else 1), 0, max(0, len(regs) - 5)))
    elif key.startswith("CM_ARMY_"):
        ui["sel"] = ("A", int(key.split("_")[2]))
    elif key.startswith("CM_REG_"):
        ui["sel"] = ("R", int(key.split("_")[2]))
        ui["tgt"] = 0
    elif key == "CM_TGT":
        ui["tgt"] += 1
    elif key.startswith("CM_ORD_"):
        name = key[7:]
        sel = ui["sel"]
        if sel and sel[0] == "R" and sel[1] < len(regs):
            sq = regs[sel[1]]
            tgt = cm_tgt(b, sq, name) if name in ("ATTACK", "FLANK", "REINFORCE") else None
            if name in ("ATTACK", "FLANK", "REINFORCE") and tgt is None:
                return True
            if sq["routed"]:
                notify("They have broken. Wait for them to rally.", 2.5)
                return True
            player_order(b, sq, name, tgt)
        elif sel and sel[0] == "A":
            arm = b["armies"]["player"]
            if sel[1] < len(arm):
                army_order(b, arm[sel[1]], name)
    elif key in ("CM_FORM", "CM_WM", "CM_WP"):
        sel = ui["sel"]
        if sel and sel[0] == "R" and sel[1] < len(regs):
            sq = regs[sel[1]]
            if sq["routed"] or sq["kind"] == "Cavalry" and key == "CM_FORM" and False:
                return True
            d = sq["dep"]
            if key == "CM_FORM":
                ok = [f for f in FORMS if not (sq["kind"] == "Cavalry" and f == "SQUARE")]
                nf = ok[(ok.index(d["form"]) + 1) % len(ok)] if d["form"] in ok else ok[0]
                reg_reform(b, sq, form=nf)
            else:
                reg_reform(b, sq, wid=d["wid"] + (-1 if key == "CM_WM" else 1))
            sq["reform_t"] = b["t"]
    return True

_draw_battle_074 = draw_battle

def draw_battle():
    _draw_battle_074()
    b = battle
    if b is None or "armies" not in b or b.get("skipping") or b.get("spec"):
        return
    if b.get("over") or b.get("result"):
        return
    ui = b["cmdui"]
    # army morale and the latest events along the top of the field
    x = 270
    for A in b["armies"]["player"][:4]:
        col = COLORS["green"] if A["mor"] > 55 else COLORS["gold"] if A["mor"] > 30 else (230, 100, 90)
        draw_text("%s %d" % (A["name"].split()[0], A["mor"]), x, 104, col, TINY)
        x += 92
    x = 270 + 380
    for A in b["armies"]["enemy"][:4]:
        pass
    ee = sum(A["mor"] * max(1, sum(len(reg_alive(s)) for s in A["regs"])) for A in b["armies"]["enemy"])
    en = sum(max(1, sum(len(reg_alive(s)) for s in A["regs"])) for A in b["armies"]["enemy"])
    if en:
        draw_text("Foe %d" % (ee / en), 840, 104, (230, 140, 130), TINY)
    ev = [e for e in b.get("events", []) if b["t"] - e[0] < 9.0][-4:] if not ui["open"] else []
    for i, (et, side, text) in enumerate(ev):
        col = (150, 200, 255) if side == "player" else (255, 170, 150)
        draw_text(text, 12, 112 + i * 14, col, TINY)
    button("B_CMD", "ORDERS", 892, 552, 62, 38, f=TINY)
    if ui["open"]:
        draw_cmd_panel(b)

def draw_cmd_panel(b):
    ui = b["cmdui"]
    R = pygame.Rect(8, 118, 478, 350)
    panel(R, (22, 26, 24))
    pygame.draw.rect(canvas, COLORS["gold"], R, 2, border_radius=8)
    draw_text("COMMAND", R.x + 10, R.y + 6, COLORS["gold"], SMALL)
    draw_text("Orders reach regiments after a delay.", R.x + 110, R.y + 10, COLORS["grey"], TINY)
    button("CM_AUTO", "AUTO", R.right - 144, R.y + 4, 66, 26, f=TINY)
    button("CM_CLOSE", "CLOSE", R.right - 72, R.y + 4, 64, 26, f=TINY)
    armies = b["armies"]["player"]
    x = R.x + 8
    for i, A in enumerate(armies[:4]):
        sel = ui["sel"] == ("A", i)
        button("CM_ARMY_%d" % i, "%s %d" % (A["name"].split()[0], A["mor"]), x, R.y + 36, 112, 26,
               (70, 90, 60) if sel else None, TINY)
        x += 116
    regs = cm_regs(b)
    for k, sq in enumerate(regs[ui["scroll"]:ui["scroll"] + 5]):
        i = ui["scroll"] + k
        y = R.y + 68 + k * 27
        sel = ui["sel"] == ("R", i)
        r = pygame.Rect(R.x + 8, y, 410, 25)
        pygame.draw.rect(canvas, (70, 90, 60) if sel else (40, 46, 40), r, border_radius=4)
        pygame.draw.rect(canvas, KIND_COL.get(sq["kind"], (200, 200, 200)), (r.x, r.y, 5, 25))
        n = len(reg_alive(sq))
        c = sq.get("cmd")
        lab = "%s (%d)" % (reg_name(sq), n)
        draw_text(lab, r.x + 10, r.y + 5, COLORS["white"], TINY)
        mor = int(sq.get("eff", sq.get("mor", 60)))
        pygame.draw.rect(canvas, (60, 30, 30), (r.x + 190, r.y + 8, 70, 8))
        col = (120, 200, 110) if mor > 55 else (230, 200, 90) if mor > 30 else (230, 90, 80)
        pygame.draw.rect(canvas, col, (r.x + 190, r.y + 8, int(70 * clamp(mor, 0, 100) / 100.0), 8))
        st = "BROKEN" if sq["routed"] else (c["name"] if c else "auto")
        draw_text(st, r.x + 268, r.y + 5, (230, 110, 90) if sq["routed"] else COLORS["grey"], TINY)
        buttons["CM_REG_%d" % i] = r
    if len(regs) > 5:
        button("CM_UP", "^", R.right - 50, R.y + 68, 40, 60)
        button("CM_DN", "v", R.right - 50, R.y + 136, 40, 60)
    sel = ui["sel"]
    selsq = None
    if sel and sel[0] == "R" and sel[1] < len(regs):
        selsq = regs[sel[1]]
        draw_text("Selected: " + reg_name(selsq), R.x + 10, R.y + 208, COLORS["white"], TINY)
    elif sel and sel[0] == "A" and sel[1] < len(armies):
        A = armies[sel[1]]
        draw_text("Selected: %s, led by %s" % (A["name"], A["cname"]), R.x + 10, R.y + 208, COLORS["white"], TINY)
    else:
        draw_text("Pick an army or a regiment, then an order.", R.x + 10, R.y + 208, COLORS["grey"], TINY)
    for j, nm in enumerate(CMD_NAMES):
        bx = R.x + 8 + (j % 5) * 94
        by = R.y + 226 + (j // 5) * 32
        button("CM_ORD_" + nm, nm, bx, by, 90, 28, f=TINY)
    if selsq is not None:
        tg = None
        for nm in ("ATTACK", "REINFORCE"):
            pass
        L = cm_target_list(b, selsq, "ATTACK")
        tg = L[ui["tgt"] % len(L)] if L else None
        draw_text("Target: " + (reg_name(tg) if tg else "none"), R.x + 10, R.y + 296, COLORS["white"], TINY)
        button("CM_TGT", "NEXT TARGET", R.x + 190, R.y + 290, 110, 26, f=TINY)
        d = selsq["dep"]
        button("CM_FORM", d["form"], R.x + 308, R.y + 290, 80, 26, f=TINY)
        button("CM_WM", "-", R.x + 392, R.y + 290, 32, 26, f=TINY)
        button("CM_WP", "+", R.x + 428, R.y + 290, 32, 26, f=TINY)
        draw_text("Width: %s" % WIDS[d["wid"] - 1][0].title(), R.x + 10, R.y + 322, COLORS["grey"], TINY)
        draw_text(CMD_HELP.get(selsq["cmd"]["name"], "") if selsq.get("cmd") else "No standing order: the commander decides.",
                  R.x + 130, R.y + 322, (200, 215, 170), TINY)

def bw_button(key):
    return deploy_button(key) or cmd_panel_button(key)

# ---- holding the shape: a regiment told to hold keeps its own geometry (width, depth, formation)

_form_hold_074 = form_hold

def form_hold(b, sq):
    if "armies" in b and sq.get("slots") and sq.get("form") and sq["kind"] != "Cavalry" and not sq.get("backup"):
        us = [u for u in sq["units"] if u.alive and u.state != "rout" and not u.support]
        if not us:
            return
        sc = 0.85 if sq["order"] == "SHIELD WALL" else 1.0
        for u in us:
            u.hold = (clamp(sq["ax"] + u.off[0], 20, WORLD_W - 20), clamp(sq["ay"] + u.off[1] * sc, 30, WORLD_H - 30))
        return
    _form_hold_074(b, sq)

# -------------------- 0.7.5: CLEANER BATTLE EFFECTS, BETTER WEATHER, HONEST GARRISONS, WORLD POWERS --------------------

# ---- A. combat effects: a CLEAN mode (the new default) thins the effects as the crowd grows

EFFECT_OPTS = ["CLEAN", "FULL", "BASIC", "OFF"]
settings.setdefault("effects", "CLEAN")

def fx_mode():
    return settings.get("effects", "CLEAN")

def fx_density(b):
    # share of combat effects that are allowed: a few at small fights, fewer in huge ones
    t = b.get("fxd_t", -9.0)
    if b["t"] - t > 1.0:
        n = sum(1 for u in b["units"] if u.alive and not u.support)
        b["fxd"] = clamp(60.0 / max(1.0, float(n)), 0.1, 0.7)
        b["fxd_t"] = b["t"]
    return b["fxd"]

_fx_on_075 = fx_on

def fx_on(b, level="BASIC"):
    if fx_mode() != "CLEAN":
        return _fx_on_075(b, level)
    if mute_sim or b.get("headless"):
        return False
    d = fx_density(b)
    return random.random() < (d if level == "FULL" else min(1.0, d * 1.4))

_spawn_fx_075 = spawn_fx

def spawn_fx(b, x, y, kind, n=1, vx=0.0, vy=0.0):
    if fx_mode() == "CLEAN":
        if kind == "dust" and random.random() < 0.55:
            return
        if len(b["fx"]) > 60:
            return
    _spawn_fx_075(b, x, y, kind, n, vx, vy)

_spawn_ev_075 = spawn_ev

def spawn_ev(b, x, y, kind, vx=0.0, vy=0.0, size=1.0, col=None):
    if fx_mode() == "CLEAN" and len(b["fx"]) > 90:
        return
    _spawn_ev_075(b, x, y, kind, vx, vy, size, col)

_draw_fx_075 = draw_fx

def draw_fx(b):
    if fx_mode() != "CLEAN":
        _draw_fx_075(b)
        return
    z = cam["zoom"]
    lo, hi = FIELD.left - 10, FIELD.right + 10
    for p in b.get("fx", ()):
        sx, sy = w2s(p[0], p[1])
        if sx < lo or sx > hi or sy < FIELD.top or sy > FIELD.bottom:
            continue
        f = clamp(p[4] / max(0.01, p[5]), 0, 1)
        k6 = p[6]
        ix, iy = int(sx), int(sy)
        if k6 in ("parry", "block", "ring"):
            rad = int((2 + f * 6 * p[7]) * z) + 1
            c = (255, 240, 170) if k6 == "parry" else (214, 176, 120)
            pygame.draw.circle(canvas, c, (ix, iy), rad, 1)
            if k6 == "parry" and f < 0.6:
                L = max(2, int((3 + f * 4) * z))
                pygame.draw.line(canvas, (255, 255, 230), (ix - L, iy), (ix + L, iy), 1)
                pygame.draw.line(canvas, (255, 255, 230), (ix, iy - L), (ix, iy + L), 1)
            continue
        if k6 == "slash":
            ang = math.atan2(p[3], p[2]) + (f - 0.5) * 1.6
            r0, r1 = 2 * z, (5 + 2.5 * p[7]) * z
            c = p[8] or (240, 240, 230)
            pygame.draw.line(canvas, c, (int(sx + math.cos(ang) * r0), int(sy + math.sin(ang) * r0)),
                             (int(sx + math.cos(ang) * r1), int(sy + math.sin(ang) * r1)), 1)
            continue
        if k6 == "fall":
            r = max(2, int(p[7] * z * 0.8))
            h = max(1, int(r * (1.0 - f * 0.8)))
            pygame.draw.ellipse(canvas, p[8], (ix - r, int(sy - h + f * r * 0.6), r * 2, h * 2))
            continue
        if k6 == "stick":
            ex, ey = int(sx - p[2] * 5 * z), int(sy - p[3] * 5 * z)
            pygame.draw.line(canvas, (225, 215, 180), (ix, iy), (ex, ey), 1)
            continue
        if k6 in ("chip", "blood", "spray"):
            c = p[8] or (150, 24, 22)
            pygame.draw.line(canvas, c, (ix, iy), (ix, iy), 1)
            continue
        if k6 == "dust":
            r = max(1, int(p[7] * z * (0.35 + 0.5 * f)))
            c = (int(160 - 26 * f), int(148 - 24 * f), int(112 - 14 * f))
            pygame.draw.circle(canvas, c, (ix, iy), r, 1)
        else:
            c = (255, int(230 - 90 * f), int(120 - 80 * f))
            pygame.draw.line(canvas, c, (ix, iy), (int(sx + p[2] * 0.03 * z), int(sy + p[3] * 0.03 * z)), 1)

# ---- B. weather that looks like weather

_wx_cache = {}

def fog_texture(w, h):
    key = ("fog", w, h)
    s = _wx_cache.get(key)
    if s is not None:
        return s
    rnd = random.Random(77)
    tw = w * 2
    try:
        s = pygame.Surface((tw, h), pygame.SRCALPHA)
    except (TypeError, AttributeError):                          # minimal test renderer
        s = pygame.Surface((tw, h))
    for _ in range(26):
        cx, cy = rnd.randint(0, tw), rnd.randint(0, h)
        rw, rh = rnd.randint(90, 230), rnd.randint(30, 80)
        for k in range(4):
            a = 7 + k * 5
            f = 1.0 - k * 0.22
            for ox in (0, -tw, tw):                              # wraps, so the layer scrolls without a seam
                pygame.draw.ellipse(s, (214, 220, 224, a), (cx + ox - int(rw * f / 2), cy - int(rh * f / 2), int(rw * f), int(rh * f)))
    _wx_cache[key] = s
    return s

def draw_weather(b):
    wx = b.get("weather", "Clear")
    if wx == "Clear":
        return
    t = b["t"]
    low = settings["graphics"] == "LOW"
    F = FIELD
    wind = math.sin(t * 0.3) * 0.5 + 0.9
    if wx == "Fog":
        if not low:
            tx = fog_texture(F.w, F.h)
            for k, (sp, ya) in enumerate(((9.0, 0), (17.0, 60))):
                off = int((t * sp) % F.w)
                canvas.blit(tx, (F.x - off, F.y + ya - 30 if k else F.y), (0, 0, F.w * 2, F.h))
        screen_tint((205, 210, 214), 30 if low else 46)
        return
    if wx in ("Rain", "Storm"):
        storm = wx == "Storm"
        screen_tint((38, 50, 72), (26 if low else 34) if not storm else (40 if low else 56))
        far = (14 if low else 30) * (2 if storm else 1)
        near = (8 if low else 22) * (2 if storm else 1)
        slant = (0.28 if storm else 0.12) * wind
        for layer, (n, sp, ln, col) in enumerate(((far, 360, 6, (112, 130, 160)), (near, 600, 12, (176, 196, 226)))):
            sp = sp * (1.25 if storm else 1.0)
            for i in range(n):
                ph = (i * 0.6180339 + layer * 0.31) % 1.0
                x = (i * 97 + layer * 41 + t * sp * slant * 0.8) % (F.w + 40) - 20 + F.x
                y = F.y + (ph * F.h + t * sp) % F.h
                pygame.draw.line(canvas, col, (int(x), int(y)), (int(x - ln * slant * 2.2), int(y + ln)), 1)
        if not low:                                               # drops hitting the ground
            for i in range(10 if not storm else 18):
                ph = (t * 2.6 + i * 0.37) % 1.0
                if ph > 0.7:
                    continue
                x = F.x + (i * 211 + 37) % F.w
                y = F.y + F.h * 0.25 + (i * 127 + 11) % int(F.h * 0.7)
                r = int(1 + ph * 6)
                pygame.draw.ellipse(canvas, (190, 205, 228), (x - r, y - r // 2, r * 2, max(1, r)), 1)
        if storm:
            fl = b.get("wx_flash", 0)
            if fl > 0.0:
                if fl > 0.2:
                    rnd = random.Random(int(t * 3))
                    x, y = F.x + rnd.randint(60, F.w - 60), F.y
                    pts = [(x, y)]
                    for _ in range(7):
                        x += rnd.randint(-22, 22)
                        y += rnd.randint(30, 52)
                        pts.append((x, y))
                    pygame.draw.lines(canvas, (240, 244, 255), False, pts, 2)
                screen_tint((235, 240, 255), int(clamp(fl / 0.3, 0.0, 1.0) * 110))
        return
    if wx == "Snow":
        screen_tint((214, 226, 244), 22 if low else 30)
        layers = ((10 if low else 16, 18, 1), (14 if low else 26, 32, 2), (8 if low else 14, 52, 3))
        for li, (n, sp, sz) in enumerate(layers):
            for i in range(n):
                x = F.x + (i * 73 + li * 31 + t * 9 + 16 * math.sin(t * 0.7 + i * 1.3)) % F.w
                y = F.y + (i * 41 + li * 17 + t * sp) % F.h
                c = (250, 252, 255) if sz > 1 else (214, 224, 240)
                if sz == 1:
                    pygame.draw.line(canvas, c, (int(x), int(y)), (int(x), int(y)), 1)
                else:
                    pygame.draw.circle(canvas, c, (int(x), int(y)), sz - 1 if sz == 2 else 2)

# ---- C. save the new default for people who still have FULL from before

_start_battle_075 = start_battle

def start_battle(tx, ty, relief=False, scn=None, headless=False):
    if settings.get("fx_ver") != 75:
        settings["fx_ver"] = 75
        settings["effects"] = "CLEAN"
    return _start_battle_075(tx, ty, relief, scn, headless)

# ---- D. the 4x battlefield: a seamless ground tile (cheap to make, cheap to draw) and culled scenery

GT_W, GT_H = 1600, 880
_gscale = {}

def ground_tex(b):
    base = ground_color(b)
    key = (b.get("name"), base, (b.get("env") or {}).get("terrain"))
    t = _gtex.get(key)
    if t is not None:
        return t
    if len(_gtex) > 2:
        _gtex.clear()
        _gscale.clear()
    rnd = random.Random(hash(b.get("name") or "x") & 0xffff)
    AF = (GT_W * GT_H) / float(BASE_W * BASE_H)
    s = pygame.Surface((GT_W, GT_H))
    s.fill(base)
    for _ in range(int(90 * AF)):                                         # soft patches (wrapped so the tile has no seam)
        c = _lt(base, rnd.choice((0.9, 0.94, 1.07, 1.12)))
        x, y, w, h = rnd.randint(0, GT_W), rnd.randint(0, GT_H), rnd.randint(60, 190), rnd.randint(30, 90)
        for ox in (0, -GT_W):
            for oy in (0, -GT_H):
                pygame.draw.ellipse(s, c, (x + ox, y + oy, w, h))
    ph = rnd.random() * 6.28
    mid = GT_H // 2
    pts = [(i * GT_W // 10, mid + int(math.sin(i * 0.6283 + ph) * 70)) for i in range(11)]   # a track that loops
    dirt = _lt(base, 1.25) if sum(base) < 560 else _lt(base, 0.85)
    dirt = (min(255, dirt[0] + 28), dirt[1], max(0, dirt[2] - 18))
    terr = (b.get("env") or {}).get("terrain", "plains")
    if terr == "plains":
        for _ in range(int(9 * AF)):
            fx, fy, fw, fh = rnd.randint(0, GT_W - 120), rnd.randint(0, GT_H - 80), rnd.randint(90, 190), rnd.randint(50, 100)
            cc = rnd.choice(((176, 164, 80), (120, 150, 70), (150, 140, 70)))
            pygame.draw.rect(s, _lt(cc, 0.92), (fx, fy, fw, fh))
            for ry in range(fy + 3, fy + fh, 6):
                pygame.draw.line(s, cc, (fx, ry), (fx + fw, ry), 2)
    elif terr == "forest":
        for _ in range(int(160 * AF)):
            pygame.draw.circle(s, rnd.choice(((92, 74, 40), (110, 88, 44), (60, 84, 44))), (rnd.randint(0, GT_W), rnd.randint(0, GT_H)), rnd.randint(2, 5))
    elif terr == "hills":
        for _ in range(int(26 * AF)):
            ox_, oy_ = rnd.randint(0, GT_W), rnd.randint(0, GT_H)
            ww = rnd.randint(10, 26)
            pygame.draw.polygon(s, (128, 126, 118), [(ox_, oy_), (ox_ + ww, oy_ - ww // 2), (ox_ + ww * 2, oy_ + 2), (ox_ + ww, oy_ + ww // 2)])
            pygame.draw.polygon(s, (160, 158, 148), [(ox_, oy_), (ox_ + ww, oy_ - ww // 2), (ox_ + ww, oy_ + ww // 2)])
    elif terr == "marsh":
        for _ in range(int(30 * AF)):
            pygame.draw.ellipse(s, (66, 98, 104), (rnd.randint(0, GT_W), rnd.randint(0, GT_H), rnd.randint(30, 90), rnd.randint(12, 30)))
        for _ in range(int(120 * AF)):
            wx_, wy_ = rnd.randint(0, GT_W), rnd.randint(0, GT_H)
            pygame.draw.line(s, (96, 120, 70), (wx_, wy_), (wx_ + 1, wy_ - rnd.randint(5, 9)), 1)
    pygame.draw.lines(s, dirt, False, pts, 22)
    pygame.draw.lines(s, _lt(dirt, 1.1), False, pts, 6)
    for _ in range(int(700 * AF)):
        x, y = rnd.randint(2, GT_W - 2), rnd.randint(8, GT_H - 2)
        pygame.draw.line(s, _lt(base, rnd.choice((0.78, 0.86, 1.18, 1.26))), (x, y), (x + rnd.randint(-2, 2), y - rnd.randint(3, 6)), 1)
    for _ in range(int(60 * AF)):
        pygame.draw.circle(s, rnd.choice(((236, 214, 96), (226, 226, 230), (214, 120, 150))), (rnd.randint(2, GT_W - 2), rnd.randint(2, GT_H - 2)), 1)
    for _ in range(int(40 * AF)):
        pygame.draw.circle(s, _lt(base, 1.35), (rnd.randint(2, GT_W - 2), rnd.randint(2, GT_H - 2)), rnd.randint(1, 2))
    _gtex[key] = s
    return s

def draw_ground(b, ground, z, low):
    base = ground_color(b)
    pygame.draw.rect(canvas, base, ground)
    if low:
        return False
    try:
        tex = ground_tex(b)
        vis = ground.clip(FIELD)
        if vis.w <= 0 or vis.h <= 0:
            return True
        OY = GT_H // 2                                           # the track runs through the middle of the field
        wx0 = max(0.0, (vis.x - ground.x) / z)
        wy0 = max(0.0, (vis.y - ground.y) / z)
        wx1 = min(float(WORLD_W), wx0 + vis.w / z + 2)
        wy1 = min(float(WORLD_H), wy0 + vis.h / z + 2)
        if z < 0.45:
            kz = int(z * 100)
            st = _gscale.get((id(tex), kz))
            if st is None:
                if len(_gscale) > 3:
                    _gscale.clear()
                st = pygame.transform.scale(tex, (max(1, int(GT_W * kz / 100.0)), max(1, int(GT_H * kz / 100.0))))
                _gscale[(id(tex), kz)] = st
            zz = kz / 100.0
            for tx in range(int(wx0 // GT_W), int(wx1 // GT_W) + 1):
                for ty in range(int((wy0 - OY) // GT_H), int((wy1 - OY) // GT_H) + 1):
                    canvas.blit(st, (int(ground.x + tx * GT_W * z), int(ground.y + (OY + ty * GT_H) * z)))
            return True
        for tx in range(int(wx0 // GT_W), int(wx1 // GT_W) + 1):
            for ty in range(int((wy0 - OY) // GT_H), int((wy1 - OY) // GT_H) + 1):
                rx0, ry0 = tx * GT_W, OY + ty * GT_H
                ix0, iy0 = max(wx0, rx0), max(wy0, ry0)
                ix1, iy1 = min(wx1, rx0 + GT_W), min(wy1, ry0 + GT_H)
                if ix1 - ix0 < 1 or iy1 - iy0 < 1:
                    continue
                sub = tex.subsurface((int(ix0 - rx0), int(iy0 - ry0), max(1, int(ix1 - ix0)), max(1, int(iy1 - iy0))))
                canvas.blit(pygame.transform.scale(sub, (max(1, int(sub.get_width() * z)), max(1, int(sub.get_height() * z)))),
                            (int(ground.x + ix0 * z), int(ground.y + iy0 * z)))
        return True
    except Exception:
        return False

def env_vis(env, key):
    # only the scenery inside (or just outside) the camera view
    bk = env.get("_bk")
    if bk is None:
        bk = env["_bk"] = {}
    g = bk.get(key)
    if g is None:
        g = {}
        for it in env[key]:
            g.setdefault((int(it[0]) // 300, int(it[1]) // 300), []).append(it)
        bk[key] = g
    z = cam["zoom"]
    hw, hh = FIELD.w / 2.0 / z + 40, FIELD.h / 2.0 / z + 60
    out = []
    for cx in range(int((cam["x"] - hw) // 300), int((cam["x"] + hw) // 300) + 1):
        for cy in range(int((cam["y"] - hh) // 300), int((cam["y"] + hh) // 300) + 1):
            c = g.get((cx, cy))
            if c:
                out.extend(c)
    return out
# ===== 0.7.5 continents: territories follow the real continent outline =====
def atlas_inside_poly(pts, x, y):
    ins = False
    n = len(pts)
    j = n - 1
    for k in range(n):
        xi, yi = pts[k]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / float(yj - yi + 1e-9) + xi:
            ins = not ins
        j = k
    return ins

def atlas_blob_norm(i):
    pts = atlas_blob_pts(i)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    return [((px - x0) / float(x1 - x0), (py - y0) / float(y1 - y0)) for px, py in pts], (x1 - x0) / float(y1 - y0)

def atlas_shape_cells(i, count):
    npts, aspect = atlas_blob_norm(i)
    best = None
    for rows in range(3, 24):
        cols = max(4, int(round(rows * aspect)))
        cs = [(x, y) for y in range(rows) for x in range(cols)
              if atlas_inside_poly(npts, (x + 0.5) / cols, (y + 0.5) / rows)]
        sc = abs(len(cs) - count)
        if best is None or sc < best[0]:
            best = (sc, cols, rows, cs)
    _, cols, rows, cs = best
    cset = set(cs)
    seen, comp = set(), []
    for p in cs:                                                  # keep the largest connected landmass
        if p in seen:
            continue
        st, cur = [p], []
        seen.add(p)
        while st:
            a = st.pop()
            cur.append(a)
            for q in ((a[0] + 1, a[1]), (a[0] - 1, a[1]), (a[0], a[1] + 1), (a[0], a[1] - 1)):
                if q in cset and q not in seen:
                    seen.add(q)
                    st.append(q)
        comp.append(cur)
    comp.sort(key=len, reverse=True)
    land = comp[0]
    for extra in comp[1:]:
        if len(extra) >= 3:
            land = land + extra                                    # island chains stay as separate islands
    return cols, rows, sorted(land)

def atlas_gen_shaped(i):
    name, desc, tw, count, homes = ATLAS_CONTS[i]
    rnd = random.Random(9100 + i)
    cols = rows = 0
    if i == 0:
        cols, rows = MAP_W, MAP_H
    cells = {}
    if i == 0:
        for y in range(rows):
            for x in range(cols):
                cells[(x, y)] = None
    else:
        cols, rows, mask = atlas_shape_cells(i, count)
        for p in mask:
            cells[p] = None
    terr = list(tw.keys())
    wts = [tw[k] for k in terr]
    seeds = {}
    for p in cells:
        t = rnd.choices(terr, wts)[0]
        if t in ("island", "lake") and rnd.random() < 0.3:
            t = terr[0]
        nb = sum(1 for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if q in cells)
        res = TERR_RES.get(t, "Grain")
        cells[p] = {"terrain": t, "res": res, "owner": None, "city": None, "river": rnd.random() < 0.18 and t not in ("mountain", "lake"),
                    "gar": 0, "nb": nb, "rich": rnd.randint(1, 5)}
    keys = list(cells.keys())
    # kingdom heartlands by nearest seed
    kseeds = []
    for h in homes:
        kseeds.append(("k", h, rnd.choice(keys)))
    mseeds = [("m", rnd.randrange(len(ATLAS_MINOR)), rnd.choice(keys)) for _ in range(max(2, count // 9))]
    for p in keys:
        best, bd = None, 1e9
        for kind, idx, sp in kseeds + mseeds:
            d = (p[0] - sp[0]) ** 2 + (p[1] - sp[1]) ** 2 + rnd.uniform(0, 3)
            if kind == "m":
                d = d * 2.4 + 1.5
            if d < bd:
                bd, best = d, (kind, idx)
        lim = 5.5 if best[0] == "k" else 2.6
        cells[p]["owner"] = best if bd < lim * lim * 0.8 + 3 else None
    for kind, idx, sp in kseeds:
        c = cells[sp]
        c["owner"] = (kind, idx)
        c["city"] = "castle"
        c["gar"] = rnd.randint(40, 90)
    for p in keys:
        c = cells[p]
        if c["city"] is None and c["owner"] and rnd.random() < 0.3:
            c["city"] = rnd.choice(["village", "village", "town", "fort"])
        c["gar"] = c["gar"] or (rnd.randint(8, 40) if c["owner"] else 0)
    return {"cols": cols, "rows": rows, "cells": cells, "year": year}


_atlas_gen_old_075 = atlas_gen

def atlas_gen(i):
    if i == 0:
        return _atlas_gen_old_075(i)
    return atlas_gen_shaped(i)

def atlas_cont_poly(i, ox, oy, cs, d, grow=1.0):
    npts, aspect = atlas_blob_norm(i)
    gw, gh = cs * d["cols"], cs * d["rows"]
    cx, cy = ox + gw / 2.0, oy + gh / 2.0
    return [(int(cx + (u - 0.5) * gw * grow), int(cy + (v - 0.5) * gh * grow)) for u, v in npts]

_atlas_sea = {}

def atlas_sea_surface():
    s = _atlas_sea.get("s")
    if s is None:
        s = pygame.Surface((960, 600))
        s.fill((40, 74, 108))
        rnd = random.Random(31)
        for k in range(200):
            x, y = rnd.randint(0, 700), rnd.randint(90, 580)
            pygame.draw.line(s, (52, 90, 126), (x, y), (x + rnd.randint(8, 20), y), 1)
        _atlas_sea["s"] = s
    return s

def draw_atlas_cont():
    i = atlas["cont"]
    canvas.blit(atlas_sea_surface(), (0, 0))
    draw_topbar()
    name, desc = ATLAS_CONTS[i][0], ATLAS_CONTS[i][1]
    d, cs, ox, oy = atlas_geom(i)
    cells = d["cells"]
    for k, col in ((1.16, (58, 108, 142)), (1.08, (78, 134, 160))):   # shallow water halo follows the coast
        pygame.draw.polygon(canvas, col, atlas_cont_poly(i, ox, oy, cs, d, k))
    for p in cells:                                               # beach underlay
        pygame.draw.rect(canvas, (226, 212, 160), (ox + p[0] * cs - 1, oy + p[1] * cs - 1, cs + 2, cs + 2), border_radius=6)
    for p, c in cells.items():
        r = pygame.Rect(ox + p[0] * cs + 2, oy + p[1] * cs + 2, cs - 4, cs - 4)
        atlas_paint_tile(r, c, p[0], p[1], atlas_owner_col_key(i, p, c), i)
        buttons["AT_T:%d,%d" % p] = r
    for p, c in cells.items():                                    # roads
        if c["city"]:
            for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)):
                cq = cells.get(q)
                if cq and cq["city"]:
                    a = (ox + p[0] * cs + cs // 2, oy + p[1] * cs + cs // 2)
                    b2 = (ox + q[0] * cs + cs // 2, oy + q[1] * cs + cs // 2)
                    pygame.draw.line(canvas, (170, 140, 96), a, b2, 3)
    now = pygame.time.get_ticks() / 1000.0
    ps = [p for p, c in cells.items() if c["city"]]
    for k in range(6 if len(ps) >= 2 else 0):
        a, b2 = ps[(k * 5) % len(ps)], ps[(k * 5 + 3) % len(ps)]
        f = (now * 0.05 + k * 0.17) % 1.0
        px = ox + (a[0] + (b2[0] - a[0]) * f) * cs + cs // 2
        py = oy + (a[1] + (b2[1] - a[1]) * f) * cs + cs // 2
        pygame.draw.rect(canvas, (250, 235, 120), (int(px) - 3, int(py) - 3, 7, 7))
        pygame.draw.rect(canvas, (40, 30, 10), (int(px) - 3, int(py) - 3, 7, 7), 1)
    panel((716, 90, 232, 480), (34, 38, 36))
    atlas_legend(724, 98)
    own = {}
    for p, c in cells.items():
        n = atlas_owner_name(atlas_tile_owner(i, p, c))
        own[n] = own.get(n, 0) + 1
    draw_text("%d territories" % len(cells), 724, 418, (235, 235, 225), TINY)
    yy = 434
    for n, v in sorted(own.items(), key=lambda kv: -kv[1])[:6]:
        draw_text("%s: %d" % (n, v), 724, yy, (200, 205, 195), TINY)
        yy += 14
    button("AT_BACK", "< WORLD", 724, 520, 216, 38, COLORS["panel2"], SMALL)
    draw_text("%s - %s" % (name.upper(), desc), 25, 62, COLORS["gold"])
    draw_text("Tap a territory for details.", 25, 80, (215, 220, 210), TINY)
# ===== 0.7.5 AI kingdoms: garrisons add up to the army, destroyed kingdoms, war replies =====
_efs_075 = enemy_force_size

def ai_house_total(h):
    n = ai_n(h)
    pl = h.get("plan")
    if pl:
        n += int(pl.get("n", 0))
    return n

_garr_cache = {"t": -1, "d": {}}

def ai_garrison_map(name):
    key = (int(pygame.time.get_ticks() // 1000), name)
    if _garr_cache["t"] == key[0] and name in _garr_cache["d"]:
        return _garr_cache["d"][name]
    if _garr_cache["t"] != key[0]:
        _garr_cache["t"] = key[0]
        _garr_cache["d"] = {}
    h = ai_h.get(name)
    tl = ai_tiles(name)
    out = {}
    if h and tl:
        tot = max(len(tl) * 5, ai_house_total(h))
        ws = {}
        for (x, y) in tl:
            border = any(0 <= x + dx < MAP_W and 0 <= y + dy < MAP_H and territories[y + dy][x + dx]["owner"] == 1
                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            ws[(x, y)] = max(1.0, territories[y][x]["strength"]) * (1.5 if border else 0.7)
        sw = sum(ws.values())
        for p, w in ws.items():
            out[p] = int(clamp(tot * w / sw, 5, 220))
    _garr_cache["d"][name] = out
    return out

def enemy_force_size(tile):
    nm = tile.get("house") if isinstance(tile, dict) else None
    if tile.get("owner") == 2 and nm in ai_h and not ai_h[nm]["dead"] and "name" in tile:
        for (x, y), v in ai_garrison_map(nm).items():
            if territories[y][x] is tile:
                return v
    return _efs_075(tile)

_draw_ai_card_075 = draw_ai_card

def draw_ai_card(h, x0):
    if not h["dead"]:
        return _draw_ai_card_075(h, x0)
    col = HOUSES.get(h["name"], (160, 160, 160))
    panel((x0, 98, 466, 322), (36, 30, 30))
    pygame.draw.rect(canvas, (90, 84, 80), (x0 + 8, 106, 8, 36))
    draw_text(h["name"].upper(), x0 + 24, 104, (150, 140, 130), SMALL)
    pygame.draw.rect(canvas, (70, 36, 32), (x0 + 330, 106, 126, 24), border_radius=6)
    draw_text("DESTROYED", x0 + 342, 110, (240, 200, 190), TINY)
    draw_text("This kingdom has fallen. It holds no lands and no army.", x0 + 14, 160, COLORS["grey"], TINY)
    draw_text("There is no one left to treat with.", x0 + 14, 180, COLORS["grey"], TINY)
    pygame.draw.line(canvas, (120, 60, 50), (x0 + 120, 240), (x0 + 340, 330), 5)
    pygame.draw.line(canvas, (120, 60, 50), (x0 + 340, 240), (x0 + 120, 330), 5)

_ai_do_075 = ai_do

def ai_do(name, act):
    h = ai_h.get(name)
    if not h or h["dead"]:
        notify("%s is destroyed. There is no one to deal with." % name, 3.0)
        return
    was = h["stance"]
    _ai_do_075(name, act)
    if act == "WAR" and was != "war" and h["stance"] == "war":
        ai_war_reply(h, was)

def ai_war_reply(h, was):
    tr = h["ruler"]["trait"]
    who = "%s %s" % ("Queen" if h["ruler"]["female"] else "King", h["ruler"]["name"])
    line = {"Warlike": "%s answers: 'At last. Our banners ride at dawn.'",
            "Treacherous": "%s answers: 'You will regret that betrayal.'"}.get(tr, "%s answers: 'You have chosen war. Be ready.'")
    ai_say(line % who, True)
    h["weary"] = max(0.0, h["weary"] - 15)
    h["cool"] = min(h.get("cool", 40.0), 6.0)
    h["force_attack"] = True
    if h.get("trade"):
        h["trade"] = False
        ai_say("%s ends the trade pact." % h["name"])
    if h.get("marriage") and was in ("peace", "alliance"):
        ai_say("The royal marriage with %s is dissolved." % h["name"])
        h["marriage"] = None
    if not h.get("plan"):
        ai_new_plan(h)
        if h.get("plan"):
            ai_say("%s musters its army against you." % h["name"], True)
# ===== 0.7.5 world powers: the other six kingdoms live, grow, fight and can fall =====
wp = {"rel": {}, "stance": {}, "trade": {}, "dead": {}, "news": [], "view": False}

def wp_reset():
    wp["rel"].clear(); wp["stance"].clear(); wp["trade"].clear(); wp["dead"].clear(); del wp["news"][:]
    wp["view"] = False

def wp_ensure():
    for k in range(len(ATLAS_KINGDOMS)):
        wp["rel"].setdefault(k, 0.0)
        wp["stance"].setdefault(k, "peace")
        wp["trade"].setdefault(k, False)
        wp["dead"].setdefault(k, False)

def wp_news(text):
    wp["news"].append("Y%d: %s" % (year, text))
    del wp["news"][:-14]
    log_event(text)

def wp_lands(k):
    out = []
    for i in range(1, len(ATLAS_CONTS)):
        d = atlas_cont(i)
        for p, c in d["cells"].items():
            if c["owner"] == ("k", k):
                out.append((i, p))
    return out

def wp_army(k):
    return sum(atlas["data"][i]["cells"][p]["gar"] for i, p in wp_lands(k))

def wp_neighbors(i, p):
    cells = atlas["data"][i]["cells"]
    return [(q, cells[q]) for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if q in cells]

def wp_year():
    wp_ensure()
    for i in range(1, len(ATLAS_CONTS)):
        atlas_cont(i)
    for i in range(1, len(ATLAS_CONTS)):
        cells = atlas["data"][i]["cells"]
        for p, c in list(cells.items()):
            o = c["owner"]
            if o is None:
                continue
            c["gar"] = min(160, c["gar"] + (2 if o[0] == "k" else 1))
            if o[0] != "k" or random.random() > 0.35:
                continue
            for q, t in wp_neighbors(i, p):                         # expand or conquer along the border
                if t["owner"] == o:
                    continue
                if t["owner"] is None and c["gar"] > 14:
                    t["owner"] = o; t["gar"] = max(6, c["gar"] // 3); c["gar"] -= t["gar"]
                    break
                if t["owner"] is not None and c["gar"] > t["gar"] * 1.5 + 10 and not (t["owner"][0] == "k" and wp_allied(o[1], t["owner"][1])):
                    old = t["owner"]
                    t["owner"] = o; t["gar"] = max(6, c["gar"] // 3); c["gar"] = max(8, c["gar"] - t["gar"])
                    if random.random() < 0.25:
                        wp_news("%s took %s from %s." % (ATLAS_KINGDOMS[o[1]][0], atlas_tname(i, q), atlas_owner_name(old)))
                    break
    for k in range(len(ATLAS_KINGDOMS)):
        n = len(wp_lands(k))
        if n == 0 and not wp["dead"][k] and k not in (4, 5, 6, 7) :
            wp["dead"][k] = True
            wp["stance"][k] = "peace"
            wp_news("%s has been destroyed!" % ATLAS_KINGDOMS[k][0])
        if not wp["dead"][k]:
            wp["rel"][k] += (0 - wp["rel"][k]) * 0.05
            if wp["trade"][k]:
                resources["Gold"] += 12 * max(1, min(6, n // 3))
            if wp["stance"][k] == "war":
                wp["rel"][k] -= 2

def wp_allied(a, b):
    return False

_ai_year_tick_075 = ai_year_tick

def ai_year_tick():
    _ai_year_tick_075()
    try:
        wp_year()
    except Exception as e:
        pass

def wp_do(k, act):
    wp_ensure()
    if wp["dead"][k]:
        notify("%s is destroyed." % ATLAS_KINGDOMS[k][0])
        return
    nm = ATLAS_KINGDOMS[k][0]
    st = wp["stance"][k]
    if act == "GIFT":
        if resources["Gold"] < 200:
            notify("Need 200 gold."); return
        resources["Gold"] -= 200; wp["rel"][k] = min(100, wp["rel"][k] + 14)
        notify("%s is pleased with your gift." % nm)
    elif act == "TRADE":
        if st != "peace" and st != "alliance":
            notify("No trade while at war."); return
        if wp["trade"][k]:
            wp["trade"][k] = False; notify("Trade pact with %s ended." % nm)
        elif wp["rel"][k] >= 10:
            wp["trade"][k] = True; wp["rel"][k] += 4; notify("Trade pact with %s: steady income each year." % nm)
        else:
            notify("%s does not trust you enough for trade (relations 10)." % nm)
    elif act == "ALLY":
        if st == "alliance":
            wp["stance"][k] = "peace"; wp["rel"][k] -= 15; notify("Alliance with %s ended." % nm)
        elif st == "peace" and wp["rel"][k] >= 40:
            wp["stance"][k] = "alliance"; wp["rel"][k] += 8; wp_news("You allied with %s." % nm)
        else:
            notify("%s will not ally yet (relations 40, at peace)." % nm)
    elif act == "WAR":
        wp["stance"][k] = "war"; wp["trade"][k] = False; wp["rel"][k] -= 40
        wp_news("You declared war on %s. It answers with threats; its fleets are far away." % nm)
    elif act == "PEACE":
        if wp["rel"][k] > -60 or random.random() < 0.5:
            wp["stance"][k] = "peace"; wp["rel"][k] += 12; wp_news("Peace with %s." % nm)
        else:
            notify("%s refuses peace for now." % nm)

_ai_button_075 = ai_button

def ai_button(key):
    global state
    if key == "WP_OPEN":
        wp_ensure(); wp["view"] = True; state = "AIDIP"; return True
    if key == "WP_CLOSE":
        wp["view"] = False; return True
    if key == "AIDIP_BACK" and wp["view"]:
        wp["view"] = False; state = "MAP"; return True
    if key.startswith("WPA_"):
        _p, act, k = key.split("_")
        wp_do(int(k), act)
        return True
    return _ai_button_075(key)

_draw_ai_diplo_075 = draw_ai_diplo

def draw_ai_diplo():
    if not wp["view"]:
        _draw_ai_diplo_075()
        button("WP_OPEN", "WORLD POWERS", 690, 62, 150, 28, COLORS["panel2"], TINY)
        return
    wp_ensure()
    canvas.fill((44, 50, 40))
    draw_topbar()
    draw_text("WORLD POWERS", 25, 67, COLORS["gold"])
    button("AIDIP_BACK", "< MAP", 848, 62, 108, 28, COLORS["panel2"], TINY)
    button("WP_CLOSE", "RIVAL HOUSES", 690, 62, 150, 28, COLORS["panel2"], TINY)
    y = 98
    for k, (nm, col, desc) in enumerate(ATLAS_KINGDOMS):
        panel((14, y, 932, 38))
        dead = wp["dead"][k]
        pygame.draw.rect(canvas, (90, 84, 80) if dead else col, (22, y + 6, 8, 26))
        n = len(wp_lands(k))
        draw_text(nm.upper(), 38, y + 3, (150, 140, 130) if dead else COLORS["white"], TINY)
        if dead:
            draw_text("DESTROYED", 38, y + 20, (220, 120, 110), TINY)
            y += 42
            continue
        st = wp["stance"][k]
        draw_text("Lands %d  Army ~%d  %s" % (n, int(round(wp_army(k) / 10.0)) * 10, st.upper() + (" + TRADE" if wp["trade"][k] else "")), 38, y + 20, COLORS["grey"], TINY)
        draw_text("Rel %+d" % int(wp["rel"][k]), 300, y + 3, COLORS["white"], TINY)
        draw_text(desc[:44], 300, y + 20, (200, 195, 170), TINY)
        for j, (act, lab) in enumerate((("GIFT", "GIFT"), ("TRADE", "TRADE"), ("ALLY", "ALLY"),
                                         ("PEACE" if st == "war" else "WAR", "PEACE" if st == "war" else "WAR"))):
            c = COLORS["red"] if act == "WAR" else COLORS["green"] if act in ("PEACE", "ALLY") else COLORS["panel2"]
            button("WPA_%s_%d" % (act, k), lab, 590 + j * 88, y + 5, 82, 28, c, TINY)
        y += 42
    draw_text("Overseas armies cannot cross the sea until the naval update (0.8); war with them is words and trade for now.", 14, y + 4, (215, 220, 200), TINY)
    for i, line in enumerate(wp["news"][-3:]):
        draw_text(line[:96], 14, y + 22 + i * 14, COLORS["white"], TINY)

_snapshot_075 = snapshot

def snapshot():
    d = _snapshot_075()
    d["wp"] = {k: v for k, v in wp.items() if k != "view"}
    ad = {}
    for i, dd in atlas["data"].items():
        if i:
            ad[str(i)] = {"year": dd["year"], "c": {"%d,%d" % p: [list(c["owner"]) if c["owner"] else None, c["gar"]] for p, c in dd["cells"].items()}}
    d["atlas_data"] = ad
    return d

_apply_snapshot_075 = apply_snapshot

def apply_snapshot(d):
    _apply_snapshot_075(d)
    wp_reset()
    try:
        w = d.get("wp") or {}
        for k in ("rel", "stance", "trade", "dead"):
            for a, b in (w.get(k) or {}).items():
                wp[k][int(a)] = b
        wp["news"].extend(w.get("news") or [])
        ad = d.get("atlas_data")
        if ad:
            atlas["data"].clear()
            for a, b in ad.items():
                dd = atlas_gen(int(a))
                dd["year"] = b["year"]
                for key, (ow, gar) in b["c"].items():
                    x, y = key.split(",")
                    cc = dd["cells"].get((int(x), int(y)))
                    if cc:
                        cc["owner"] = tuple(ow) if ow else None
                        cc["gar"] = gar
                atlas["data"][int(a)] = dd
    except Exception:
        pass
# ===== 0.7.6 performance: spatial grid for target picking =====
PT_CELL = 36.0
_pt_cache = {}

def _pt_grid(foes):
    c = _pt_cache
    e = c.get(id(foes))
    if e is not None and e[0] is foes and e[1] == len(foes):
        return e[2]
    if len(c) > 6:
        c.clear()
    g = {}
    cs = PT_CELL
    for f in foes:
        k = (int(f.x // cs), int(f.y // cs))
        l = g.get(k)
        if l is None:
            g[k] = [f]
        else:
            l.append(f)
    c[id(foes)] = (foes, len(foes), g, {})
    return g

def _pt_score(u, uk, f):
    d2 = (f.x - u.x) ** 2 + (f.y - u.y) ** 2
    if uk != "Archers":
        d2 *= 1.0 + 0.7 * f.att
    fk = f.kind
    if uk == "Cavalry" and fk == "Archers":
        d2 *= 0.35
    elif uk == "Cavalry" and fk == "Spearmen":
        d2 *= 2.4
    elif uk == "Spearmen" and fk == "Cavalry":
        d2 *= 0.5
    elif uk == "Archers" and f.shielded and fk != "Archers":
        d2 *= 1.8
    elif uk == "Infantry" and fk == "Archers":
        d2 *= 0.7
    if uk == "Archers" and not f.support and f.kit["armor"][0] >= 4:
        d2 *= 1.5                   # arrows are wasted on plate
    if f.hp < 0.35 * f.maxhp:
        d2 *= 0.6
    return d2

def pick_target_fast(u, foes):
    h = u.hunt
    if h is not None and h.alive and (h.x - u.x) ** 2 + (h.y - u.y) ** 2 < 260.0 ** 2 \
            and (h.att < 3 or u.kind == "Cavalry" or u.kind == "Archers"):
        return h
    if len(foes) < 60:
        best, bd, uk = None, 1e18, u.kind
        for f in foes:
            d2 = _pt_score(u, uk, f)
            if d2 < bd:
                best, bd = f, d2
        return best
    g = _pt_grid(foes)
    cs = PT_CELL
    cx, cy = int(u.x // cs), int(u.y // cs)
    uk = u.kind
    mm = 0.21 if uk == "Cavalry" else 0.3 if uk == "Spearmen" else 0.6
    best, bd = None, 1e18
    seen = 0
    for k in range(0, 4):
        if k == 0:
            cells = [(cx, cy)]
        else:
            cells = [(cx + i, cy - k) for i in range(-k, k + 1)] + [(cx + i, cy + k) for i in range(-k, k + 1)] \
                + [(cx - k, cy + j) for j in range(-k + 1, k)] + [(cx + k, cy + j) for j in range(-k + 1, k)]
        for cell in cells:
            l = g.get(cell)
            if l:
                seen += len(l)
                for f in l:
                    d2 = _pt_score(u, uk, f)
                    if d2 < bd:
                        best, bd = f, d2
        if best is not None and (seen >= 9 or mm * (k * cs) ** 2 >= bd) and k >= 1 or best is not None and mm * (k * cs) ** 2 >= bd:
            return best
    # nobody close: share one full scan between all soldiers of the same kind standing in the same patch
    far = _pt_cache[id(foes)][3]
    key = (uk, int(u.x // 200), int(u.y // 200))
    r = far.get(key)
    if r is not None and r.alive:
        return r
    best, bd = None, 1e18
    for f in foes:
        d2 = _pt_score(u, uk, f)
        if d2 < bd:
            best, bd = f, d2
    far[key] = best
    return best

_pick_target_074 = pick_target_fast

# ---- crowd drawing: far-away soldiers in big battles are cheap two-shape sprites
_draw_soldier_076 = draw_soldier

def draw_soldier(u):
    b = battle
    if b is not None and not u.support and u.down <= 0.0 and not u.leader and len(b["units"]) > 300 and cam["zoom"] < 0.9:
        z = cam["zoom"]
        r = max(2, int(UNIT_STATS[u.kind]["r"] * z))
        if r <= 5:
            sx, sy = w2s(u.x, u.y)
            if sx < -20 or sx > LOGICAL_W + 20 or sy < FIELD.top - 20 or sy > FIELD.bottom + 20:
                return
            col = (250, 245, 230) if u.hurt > 0 else (getattr(u, "tint", None) or faction_color(u.side))
            if u.state == "rout":
                col = shade(col, 0.7)
            ix, iy = int(sx), int(sy)
            if u.kind == "Cavalry":
                pygame.draw.rect(canvas, col, (ix - r - 1, iy - r // 2 - 1, r * 2 + 2, r + 2))
                pygame.draw.rect(canvas, (25, 25, 25), (ix - r - 1, iy - r // 2 - 1, r * 2 + 2, r + 2), 1)
            else:
                pygame.draw.rect(canvas, col, (ix - r // 2 - 1, iy - r, r + 2, r * 2))
                pygame.draw.rect(canvas, (25, 25, 25), (ix - r // 2 - 1, iy - r, r + 2, r * 2), 1)
                if u.kind == "Archers":
                    pygame.draw.line(canvas, (230, 220, 180), (ix + u.face * (r + 1), iy - r), (ix + u.face * (r + 1), iy + r), 1)
                elif u.kind == "Spearmen":
                    pygame.draw.line(canvas, (225, 225, 215), (ix, iy - r), (ix + u.face * (r + 3), iy - r - 3), 1)
            return
    return _draw_soldier_076(u)

# ---- adaptive simulation step: big battles use a longer step so the phone keeps up
def sim_dt_for(b):
    if b.get("pvp"):
        return SIM_DT
    n = len(b["units"])
    return SIM_DT if n < 260 else SIM_DT * 1.5 if n < 480 else SIM_DT * 2.0

_update_battle_076 = update_battle

def update_battle(dt):
    global battle_acc, duck_timer
    b = battle
    if b is not None and b.get("skipping"):
        return _update_battle_076(dt)
    if b is None or b["result"] is not None or battle_paused or b.get("spec"):
        return
    duck_timer = max(0.0, duck_timer - dt)
    battle_acc += dt * battle_speed
    sd = sim_dt_for(b)
    steps = 0
    while battle_acc >= sd and steps < 6:
        battle_step(b, sd)
        battle_acc -= sd
        steps += 1
    if steps >= 6:
        battle_acc = 0.0
    flush_sfx(b)
    if b.get("pvp") and mp["on"]:
        mp_battle_tick(b, dt)
    if b["over"] and b["end_timer"] <= 0:
        finalize_battle(b)
# ===== 0.7.6 structures are solid: they block movement, stop arrows and shape the fight =====
STRUCT_FX["house"] = (34, 26, 0.8, 0.5, 0.35, 1.0)
STRUCT_FX["barn"] = (54, 36, 0.8, 0.5, 0.30, 1.2)
STRUCT_FX["wall"] = (74, 10, 0.35, 0.3, 0.50, 1.0)
STRUCT_FX["tower"] = (22, 22, 0.7, 0.5, 0.45, 1.5)
STRUCT_FX["hut"] = (28, 24, 0.8, 0.5, 0.25, 1.0)
STRUCT_FX["tent"] = (30, 22, 0.85, 0.6, 0.15, 1.0)
STRUCT_FX["wagon"] = (46, 14, 0.4, 0.3, 0.45, 1.2)

SOLID_ALL = ("house", "barn", "tower", "wall", "hut", "tent", "well", "wagon", "totem")
SOLID_CAV = ("fence", "stakes")                 # foot soldiers climb over; horses will not
ARROW_STOP = ("house", "barn", "tower", "wall", "hut", "tent", "wagon")
SB_CELL = 40

def struct_index(b):
    env = b["env"]
    sts = env.get("structs") or []
    c = b.get("_sx")
    if c is not None and c[0] == len(sts):
        return c[1]
    idx = {}
    for s in sts:
        k = s["kind"]
        if k not in SOLID_ALL and k not in SOLID_CAV:
            continue
        x0, y0, x1, y1 = s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]
        for gx in range(int(x0 // SB_CELL) - 1, int(x1 // SB_CELL) + 2):
            for gy in range(int(y0 // SB_CELL) - 1, int(y1 // SB_CELL) + 2):
                idx.setdefault((gx, gy), []).append((x0, y0, x1, y1, k, s))
    b["_sx"] = (len(sts), idx)
    return idx

def struct_collide(b):
    idx = struct_index(b)
    if not idx:
        return
    t = b["t"]
    get = idx.get
    for u in b["units"]:
        if not u.alive or u.state == "rout":
            continue
        l = get((int(u.x // SB_CELL), int(u.y // SB_CELL)))
        if not l:
            continue
        cav = u.kind == "Cavalry"
        if getattr(u, "role", None) == "post":
            continue                                              # men on a wall-walk or tower stand ON the structure
        r = 9.0 if cav else 6.0
        for (x0, y0, x1, y1, k, s) in l:
            if k in SOLID_CAV and not cav:
                continue
            if u.x > x0 - r and u.x < x1 + r and u.y > y0 - r and u.y < y1 + r:
                dl, dr, dt_, db = u.x - (x0 - r), (x1 + r) - u.x, u.y - (y0 - r), (y1 + r) - u.y
                m = min(dl, dr, dt_, db)
                if m == dl:
                    u.x = x0 - r
                    u.y += 1.6 if u.y >= (y0 + y1) / 2 else -1.6       # slide round the end instead of sticking
                elif m == dr:
                    u.x = x1 + r
                    u.y += 1.6 if u.y >= (y0 + y1) / 2 else -1.6
                elif m == dt_:
                    u.y = y0 - r
                    u.x += 1.6 if u.x >= (x0 + x1) / 2 else -1.6
                else:
                    u.y = y1 + r
                    u.x += 1.6 if u.x >= (x0 + x1) / 2 else -1.6
                if k == "stakes" and cav and t - getattr(u, "stk_t", -9.0) > 1.2:
                    u.stk_t = t                                       # horses impale themselves on stakes
                    u.hp -= 0.12 * u.maxhp
                    u.stun = max(u.stun, 0.5)
                    if u.hp <= 0:
                        kill(u, b, None)
                        break

_battle_step_076 = battle_step

def battle_step(b, dt):
    _battle_step_076(b, dt)
    if not b["over"] and b.get("env"):
        struct_collide(b)

_update_arrows_076 = update_arrows

def update_arrows(b, dt, active):
    arrows = b["arrows"]
    if arrows and b.get("env"):
        idx = struct_index(b)
        if idx:
            step = ARROW_SPEED * dt
            n = max(1, int(step // 12) + 1)
            get = idx.get
            for a in arrows[:]:
                src = a.get("src")
                dst = a.get("dst")
                for i in range(1, n + 1):
                    px = a["x"] + a["vx"] * step * i / n
                    py = a["y"] + a["vy"] * step * i / n
                    l = get((int(px // SB_CELL), int(py // SB_CELL)))
                    if not l:
                        continue
                    stop = False
                    for (x0, y0, x1, y1, k, s) in l:
                        if k in ARROW_STOP and x0 <= px <= x1 and y0 <= py <= y1:
                            if src is not None and x0 - 16 <= src.x <= x1 + 16 and y0 - 16 <= src.y <= y1 + 16:
                                continue                              # shooting from the wall or tower itself
                            if dst is not None and getattr(dst, "role", None) == "post" and x0 - 16 <= dst.x <= x1 + 16 and y0 - 16 <= dst.y <= y1 + 16:
                                continue                              # the target stands on this very wall
                            stop = True
                            break
                    if stop:
                        arrows.remove(a)
                        if not mute_sim and not b.get("headless") and random.random() < 0.3:
                            try:
                                spawn_fx(b, px, py, "spark", 1)
                            except Exception:
                                pass
                        break
    _update_arrows_076(b, dt, active)
# ===== 0.7.6 cavalry and archers, from the research =====
# Cavalry: shock cavalry won by momentum (couched lance), by morale shock, and by hitting flanks and rear;
#   horses balk at braced spears and stakes; light horse run down broken men.
# Archers: no drilled volleys (each shoots in his own time), 24 arrows a quiver and two quivers, aimed close shots
#   hit harder than long lobbed ones, wet strings slacken in rain, and arrows are wasted on plate.
UNIT_STATS["Cavalry"].update({"hp": 190, "dmg": 21, "speed": 100})
ARCHER_QUIVER = 36

_hit_076 = hit

def hit(target, dmg, attacker, b, ranged=False, charge=False):
    if attacker is not None and not getattr(attacker, "support", False):
        ak = attacker.kind
        if charge and ak == "Cavalry":
            dmg *= 0.8 + 1.4 * min(1.0, attacker.run / 200.0)         # the longer the run-up, the harder the lance lands
            dx = target.x - attacker.x
            tf = -1 if target.side == "enemy" else 1                    # the way the target is facing
            if dx * tf < -6:                                           # struck from behind
                dmg *= 1.4
                sq = target.sq
                if sq and "mor" in sq:
                    sq["mor"] = max(0.0, sq["mor"] - 0.6)
            elif abs(target.y - attacker.y) > abs(dx) * 1.3:           # struck on the flank
                dmg *= 1.2
        elif ak == "Cavalry" and target.state == "rout":
            dmg *= 1.5                                                 # horse ride down a broken enemy
        if ranged and ak == "Archers":
            r = max(1.0, attacker.range)
            d = math.hypot(target.x - attacker.x, target.y - attacker.y)
            dmg *= clamp(1.25 - 0.6 * d / r, 0.65, 1.25)               # aimed close shots bite, lobbed ones tire out
    return _hit_076(target, dmg, attacker, b, ranged, charge)

_ram_impact_076 = ram_impact

def ram_impact(u, tg, b, foes):
    sq = tg.sq
    braced = tg.kind == "Spearmen" and sq is not None and sq["order"] in ("HOLD", "SHIELD WALL")
    if braced and u.run > 60.0 and random.random() < 0.35:
        u.run = 0.0                                                    # the horse refuses the wall of points
        u.stun = max(u.stun, 0.5)
        u.charge = False
        return
    _ram_impact_076(u, tg, b, foes)
    if sq is not None and "mor" in sq and not braced:
        sq["mor"] = max(0.0, sq["mor"] - 1.2 * (0.5 + min(1.0, u.run / 200.0)))   # the shock itself breaks nerve

_shoot_076 = shoot

def shoot(u, tg, b):
    a = getattr(u, "ammo", None)
    if a is None:
        a = u.ammo = ARCHER_QUIVER + random.randint(0, 8)
    if a <= 0:
        return
    wx = b.get("weather")
    if wx in ("Rain", "Storm") and random.random() < (0.12 if wx == "Rain" else 0.25):
        u.ammo = a - 1                                                 # a slack wet string: the arrow is wasted
        return
    u.ammo = a - 1
    _shoot_076(u, tg, b)

_soldier_ai_076 = soldier_ai

def soldier_ai(u, b, dt, foes, t):
    if u.kind == "Archers" and getattr(u, "ammo", 1) <= 0:
        d = 1 if u.side == "player" else -1
        u.timer -= dt
        tg = u.target
        if tg is not None and tg.alive and math.hypot(tg.x - u.x, tg.y - u.y) < 18.0:
            if u.timer <= 0:
                u.timer = 1.2
                u.swing = 0.2
                _hit_076(tg, u.dmg * 0.5, u, b, False)                 # no arrows left: a dagger, if cornered
            return
        move_to(u, u.home[0] - d * 90.0, u.home[1], u.speed * 0.8, dt)   # otherwise fall back behind the line
        u.face = d
        u.retarget -= dt
        if u.retarget <= 0:
            u.retarget = 0.7
            u.target = pick_target(u, foes)
        return
    if u.kind == "Archers" and not hasattr(u, "ammo"):
        u.ammo = ARCHER_QUIVER + random.randint(0, 8)
        u.timer = random.random() * u.cd                              # nobody looses on the same beat
    return _soldier_ai_076(u, b, dt, foes, t)
# ===== 0.7.6 Valdoria takes the shape of its own continent (presentation only: every tile, owner and save stays) =====
_vw_cache = {}

def valdoria_soft(theta):
    pts = _vw_cache.get("rr")
    if pts is None:
        rnd = random.Random(7000)
        ph = [rnd.uniform(0, 6.28) for _ in range(4)]
        def rr(a):
            return 0.68 + 0.17 * math.sin(a * 2 + ph[0]) + 0.12 * math.sin(a * 3 + ph[1]) + 0.07 * math.sin(a * 5 + ph[2]) + 0.05 * math.sin(a * 9 + ph[3])
        vals = [rr(k / 72.0 * 6.2832) for k in range(72)]
        pts = _vw_cache["rr"] = (rr, min(vals), max(vals))
    rr, lo, hi = pts
    return 0.80 + 0.20 * (rr(theta) - lo) / max(1e-6, hi - lo)

VAL_HW, VAL_HH = 312.0, 168.0

def valdoria_warp(u, v):
    # unit square -> unit disk (area friendly) -> the coast of Valdoria
    px = u * math.sqrt(max(0.0, 1.0 - v * v / 2.0))
    py = v * math.sqrt(max(0.0, 1.0 - u * u / 2.0))
    th = math.atan2(py, px) % 6.2832
    s = valdoria_soft(th)
    mx, my, tw, thh, gap = MAP_GEOM
    cx = mx + MAP_W * (tw + gap) / 2.0 - gap / 2.0
    cy = my + MAP_H * (thh + gap) / 2.0 - gap / 2.0
    return cx + px * s * VAL_HW, cy + py * s * VAL_HH

def valdoria_center(x, y):
    return valdoria_warp((x + 0.5) / MAP_W * 2.0 - 1.0, (y + 0.5) / MAP_H * 2.0 - 1.0)

def valdoria_tile_geom(x, y):
    g = _vw_cache.get(("t", x, y))
    if g is not None:
        return g
    cx, cy = valdoria_center(x, y)
    xa, xb = max(0, x - 1), min(MAP_W - 1, x + 1)
    ya, yb = max(0, y - 1), min(MAP_H - 1, y + 1)
    ax, ay = valdoria_center(xa, y)
    bx, by = valdoria_center(xb, y)
    w = math.hypot(bx - ax, by - ay) / max(1, xb - xa)
    ax, ay = valdoria_center(x, ya)
    bx, by = valdoria_center(x, yb)
    h = math.hypot(bx - ax, by - ay) / max(1, yb - ya)
    mx, my, tw, th, gap = MAP_GEOM
    g = (cx, cy, max(34.0, min(w, tw + gap) * 0.96), max(34.0, min(h, th + gap) * 0.96))
    _vw_cache[("t", x, y)] = g
    return g

def map_rect(x, y):
    mx, my, tw, th, gap = MAP_GEOM
    z = map_cam["z"]
    cx, cy, w, h = valdoria_tile_geom(int(x), int(y))
    sx = mx + (cx - mx) * z + map_cam["ox"]
    sy = my + (cy - my) * z + map_cam["oy"]
    return pygame.Rect(int(sx - w * z / 2.0), int(sy - h * z / 2.0), int(w * z), int(h * z))

def _map_pt(px, py):
    mx, my = MAP_GEOM[0], MAP_GEOM[1]
    z = map_cam["z"]
    return (int(mx + (px - mx) * z + map_cam["ox"]), int(my + (py - my) * z + map_cam["oy"]))

def valdoria_coast(grow):
    mx, my, tw, th, gap = MAP_GEOM
    cx = mx + MAP_W * (tw + gap) / 2.0 - gap / 2.0
    cy = my + MAP_H * (th + gap) / 2.0 - gap / 2.0
    pts = []
    for k in range(64):
        a = k / 64.0 * 6.2832
        s = valdoria_soft(a) * grow
        pts.append((cx + math.cos(a) * s * VAL_HW * 1.04, cy + math.sin(a) * s * VAL_HH * 1.07))
    return pts

_map_sea_surf = {}

def draw_map_sea():
    vx, vy, vw, vh = MAP_VIEW
    s = _map_sea_surf.get("s")
    if s is None:
        s = pygame.Surface((vw, vh))
        s.fill((40, 74, 108))
        rnd = random.Random(12)
        for k in range(110):
            x, y = rnd.randint(0, vw), rnd.randint(0, vh)
            pygame.draw.line(s, (52, 90, 126), (x, y), (x + rnd.randint(8, 22), y), 1)
        _map_sea_surf["s"] = s
    canvas.blit(s, (vx, vy))
    for grow, col in ((1.16, (58, 108, 142)), (1.08, (78, 134, 160)), (1.02, (226, 212, 160))):
        pygame.draw.polygon(canvas, col, [_map_pt(px, py) for px, py in valdoria_coast(grow)])
    pygame.draw.polygon(canvas, (96, 124, 80), [_map_pt(px, py) for px, py in valdoria_coast(0.97)])

_clamp_map_cam_076 = clamp_map_cam

def clamp_map_cam():
    z = clamp(map_cam["z"], 1.0, 2.5)
    map_cam["z"] = z
    mx, my = MAP_GEOM[0], MAP_GEOM[1]
    lo_x, hi_x = mx + 297 - 330, mx + 297 + 330           # the land plus a margin of sea
    W, H = 660 * z, 372 * z
    map_cam["ox"] = clamp(map_cam["ox"], min(0.0, 644 - W), 0.0)
    map_cam["oy"] = clamp(map_cam["oy"], min(0.0, 352 - H), 0.0)

# ---- notices no longer cover the WATCH (battle ping) bar at the bottom of the screen
def draw_notice():
    if message_timer > 0:
        if state == "BATTLE":
            x, y = 330, FIELD.bottom - 30
        else:
            x, y = 340, (550 if pings else 564)
        pygame.draw.rect(canvas, (25, 25, 22), (x, y, 600, 26), border_radius=6)
        draw_text(message[:95], x + 10, y + 7, COLORS["gold"], TINY)
# ===== 0.7.7 path finding: soldiers walk round walls and through gates instead of pressing against them =====
SOLID_ALL = SOLID_ALL + ("keep", "barracks", "stable", "hall", "granary", "gatehouse")
ARROW_STOP = ARROW_STOP + ("keep", "barracks", "stable", "hall", "granary", "gatehouse")

def _solid_at(idx, px, py, m, cav):
    l = idx.get((int(px // SB_CELL), int(py // SB_CELL)))
    if not l:
        return None
    for ent in l:
        x0, y0, x1, y1, k, s = ent
        if k in SOLID_CAV and not cav:
            continue
        if x0 - m < px < x1 + m and y0 - m < py < y1 + m:
            return ent
    return None

def _comps(b):
    c = b.get("_cmp")
    sts = b["env"].get("structs") or []
    if c is not None and c[0] == len(sts):
        return c[1]
    walls = [s for s in sts if s["kind"] in ("wall", "tower", "gatehouse")]
    par = list(range(len(walls)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(len(walls)):
        a = walls[i]
        for j in range(i + 1, len(walls)):
            c2_ = walls[j]
            if a["x"] <= c2_["x"] + c2_["w"] + 3 and c2_["x"] <= a["x"] + a["w"] + 3 \
                    and a["y"] <= c2_["y"] + c2_["h"] + 3 and c2_["y"] <= a["y"] + a["h"] + 3:
                par[find(i)] = find(j)
    box = {}
    for i, s in enumerate(walls):
        r = find(i)
        x0, y0, x1, y1 = s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]
        o = box.get(r)
        box[r] = (x0, y0, x1, y1) if o is None else (min(o[0], x0), min(o[1], y0), max(o[2], x1), max(o[3], y1))
    out = {}
    for i, s in enumerate(walls):
        out[id(s)] = box[find(i)]
    b["_cmp"] = (len(sts), out)
    return out

import heapq

NAV_C = 14.0
NAV_CL = 9.0           # keep-out distance of a walking man from any solid (his body plus a little room)
NAV_CL_CAV = 13.0

def nav_blocked(idx, px, py, cl, cav):
    l = idx.get((int(px // SB_CELL), int(py // SB_CELL)))
    if not l:
        return False
    for (x0, y0, x1, y1, k, s) in l:
        if k in SOLID_CAV and not cav:
            continue
        if x0 - cl < px < x1 + cl and y0 - cl < py < y1 + cl:
            return True
    return False

def _nav_state(b):
    st = b.get("_nav")
    n = len(b["env"].get("structs") or [])
    if st is None or st["n"] != n:
        st = {"n": n, "cell": {}, "snap": {}, "paths": {}}
        b["_nav"] = st
    return st

def nav_cell_free(b, idx, st, cx, cy, cav):
    key = (cav, cx, cy)
    v = st["cell"].get(key)
    if v is None:
        v = not nav_blocked(idx, (cx + 0.5) * NAV_C, (cy + 0.5) * NAV_C, NAV_CL_CAV if cav else NAV_CL, cav)
        st["cell"][key] = v
    return v

def nav_line_clear(idx, x0, y0, x1, y1, cl, cav):
    d = math.hypot(x1 - x0, y1 - y0)
    n = int(d // 6.0) + 1
    for i in range(1, n + 1):
        t = i / float(n)
        if nav_blocked(idx, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, cl, cav):
            return False
    return True

def nav_snap(b, x, y, cav, cl=None):
    """A spot nobody can stand in (inside a wall, a house) is moved to the nearest open ground."""
    idx = struct_index(b)
    if not idx:
        return x, y
    cl = cl if cl is not None else (NAV_CL_CAV if cav else NAV_CL) - 3.0
    if not nav_blocked(idx, x, y, cl, cav):
        return x, y
    st = _nav_state(b)
    key = (cav, int(x // 8), int(y // 8))
    r = st["snap"].get(key)
    if r is not None:
        return r
    best = (x, y)
    for ring in range(1, 40):
        rad = ring * 7.0
        bd = 1e18
        found = None
        n = 8 + ring * 3
        for k in range(n):
            a = k * 6.2832 / n
            px, py = x + math.cos(a) * rad, y + math.sin(a) * rad
            if not nav_blocked(idx, px, py, cl, cav):
                found = (px, py)
                break
        if found is not None:
            best = found
            break
    st["snap"][key] = best
    return best

def nav_path(b, sx, sy, gx, gy, cav, cap=2600):
    """A* on a 14 px grid with the keep-out distance of a man (or horse) baked in, then straightened.
    Returns a list of waypoints ending at the (snapped) goal, or None."""
    idx = struct_index(b)
    st = _nav_state(b)
    gx, gy = nav_snap(b, gx, gy, cav)
    C = NAV_C
    scx, scy = int(sx // C), int(sy // C)
    gcx, gcy = int(gx // C), int(gy // C)
    cl = NAV_CL_CAV if cav else NAV_CL
    cellfree = nav_cell_free

    def free(cx, cy):
        if cellfree(b, idx, st, cx, cy, cav):
            return True
        if abs(cx - scx) <= 2 and abs(cy - scy) <= 2:
            return not nav_blocked(idx, (cx + 0.5) * C, (cy + 0.5) * C, 4.0, cav)      # a man pressed to a wall may leave it
        return False
    if (scx, scy) == (gcx, gcy):
        return [(gx, gy)]
    start = (scx, scy)
    goal = (gcx, gcy)
    openh = [(0.0, 0, start)]
    gs = {start: 0.0}
    came = {}
    closed = set()
    cnt = 0
    best, bh = start, 1e18
    exp = 0
    SQ = 1.41421
    while openh and exp < cap:
        f, _, cur = heapq.heappop(openh)
        if cur in closed:
            continue
        closed.add(cur)
        exp += 1
        if cur == goal:
            best = cur
            break
        cx, cy = cur
        dxg, dyg = abs(goal[0] - cx), abs(goal[1] - cy)
        h = (dxg + dyg) - 0.5858 * min(dxg, dyg)
        if h < bh:
            bh, best = h, cur
        g0 = gs[cur]
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nx, ny = cx + ddx, cy + ddy
            nb = (nx, ny)
            if nb in closed or not free(nx, ny):
                continue
            if ddx and ddy and not (free(cx + ddx, cy) and free(cx, cy + ddy)):
                continue
            ng = g0 + (SQ if (ddx and ddy) else 1.0)
            if ng < gs.get(nb, 1e18):
                gs[nb] = ng
                came[nb] = cur
                ex, ey = abs(goal[0] - nx), abs(goal[1] - ny)
                hh = (ex + ey) - 0.5858 * min(ex, ey)
                cnt += 1
                heapq.heappush(openh, (ng + 1.25 * hh, cnt, nb))
    b["_nav_exp"] = b.get("_nav_exp", 0) - exp
    cells = [best]
    while cells[-1] in came:
        cells.append(came[cells[-1]])
    cells.reverse()
    pts = [((c[0] + 0.5) * C, (c[1] + 0.5) * C) for c in cells[1:]]
    if best == goal:
        pts.append((gx, gy))
    if not pts:
        return None
    # string pulling: skip every waypoint that can be reached in a straight, clear line
    out = []
    cx_, cy_ = sx, sy
    i = 0
    n = len(pts)
    ccl = cl - 2.0
    while i < n:
        j = n - 1
        while j > i and not nav_line_clear(idx, cx_, cy_, pts[j][0], pts[j][1], ccl, cav):
            j -= 1
        out.append(pts[j])
        cx_, cy_ = pts[j]
        i = j + 1
    return out

_move_to_077 = move_to
NAV_PLAN_EXP = 6000

def move_to(u, x, y, spd, dt):
    b = battle
    if b is not None and u.state != "rout":
        env = b.get("env")
        if env:
            idx = struct_index(b)
            if idx:
                now = b["t"]
                cav = u.kind == "Cavalry"
                x, y = nav_snap(b, x, y, cav)
                path = getattr(u, "pth", None)
                # stuck watch: a man who is trying to go somewhere but has not moved for a second re-plans
                sp = getattr(u, "_sp", None)
                force = False
                if sp is None:
                    u._sp = (u.x, u.y, now)
                elif now - sp[2] >= 1.0:
                    moved = math.hypot(u.x - sp[0], u.y - sp[1])
                    if moved < 0.3 * spd and math.hypot(x - u.x, y - u.y) > 26.0 and now > DEPLOY_TIME:
                        u.stk = getattr(u, "stk", 0) + 1
                        u.pth = path = None
                        force = True
                        a = (getattr(u, "uid", 0) * 2.399) % 6.2832
                        u.x += math.cos(a) * 3.0 * min(u.stk, 3)          # shake loose from a corner
                        u.y += math.sin(a) * 3.0 * min(u.stk, 3)
                    else:
                        u.stk = 0
                    u._sp = (u.x, u.y, now)
                if path:
                    if now > u.pth_exp:
                        u.pth = path = None
                    else:
                        wx, wy = path[0]
                        while path and math.hypot(wx - u.x, wy - u.y) < 10.0:
                            path.pop(0)
                            if path:
                                wx, wy = path[0]
                        if not path:
                            u.pth = path = None
                        else:
                            # the goal drifted far from where the plan ends and the way to it is open: drop the plan
                            if math.hypot(x - u.pth_goal[0], y - u.pth_goal[1]) > 90.0 and now - u.pth_t > 0.6:
                                u._lk = 0.0                              # the goal moved: look again, re-plan if the way is shut
                                u.pth = path = None
                            else:
                                x, y = wx, wy
                if not path:
                    dx, dy = x - u.x, y - u.y
                    d = math.hypot(dx, dy)
                    if d > 6.0:
                        cl = (NAV_CL_CAV if cav else NAV_CL) - 2.0
                        L = min(d, 36.0)
                        ux, uy = dx / d, dy / d
                        far = False
                        if now >= getattr(u, "_lk", 0.0):
                            # look the whole way to the goal now and then: a wall is seen from far away, not on arrival
                            u._lk = now + 0.45 + (getattr(u, "uid", 0) % 7) * 0.07
                            n_ = int(min(d, 1100.0) // 14.0)
                            for i_ in range(2, n_ + 1):
                                f_ = i_ * 14.0
                                if nav_blocked(idx, u.x + ux * f_, u.y + uy * f_, cl, cav):
                                    far = True
                                    break
                        if far or nav_blocked(idx, u.x + ux * L, u.y + uy * L, cl, cav) or nav_blocked(idx, u.x + ux * L * 0.5, u.y + uy * L * 0.5, cl, cav):
                            st = _nav_state(b)
                            key = (cav, int(u.x // 56), int(u.y // 56), int(x // 70), int(y // 70))
                            ent = st["paths"].get(key)
                            p2 = None
                            if ent is not None and now < ent[0] and nav_line_clear(idx, u.x, u.y, ent[1][0][0], ent[1][0][1], cl, cav):
                                p2 = list(ent[1])                        # a comrade already found the way: follow it
                            elif b.get("_nav_exp", NAV_PLAN_EXP) > 0 or force:
                                p2 = nav_path(b, u.x, u.y, x, y, cav)
                                if p2:
                                    st["paths"][key] = (now + 9.0, list(p2))
                            if p2:
                                u.pth = p2
                                u.pth_exp = now + 9.0
                                u.pth_goal = (x, y)
                                u.pth_t = now
                                x, y = p2[0]
    return _move_to_077(u, x, y, spd, dt)

_battle_step_077a = battle_step

def battle_step(b, dt):
    b["_nav_exp"] = NAV_PLAN_EXP
    if b.get("_uidn", 0) != len(b["units"]):          # every soldier gets an id (some creation paths never set one)
        for i_, u_ in enumerate(b["units"]):
            if not hasattr(u_, "uid"):
                u_.uid = i_
        b["_uidn"] = len(b["units"])
    _battle_step_077a(b, dt)
# ===== 0.7.7 real strongholds: forts with garrisons, watchtowers with archers, villages with residents =====
STRUCT_FX["keep"] = (128, 100, 0.8, 0.5, 0.45, 1.3)
STRUCT_FX["barracks"] = (108, 56, 0.8, 0.5, 0.40, 1.0)
STRUCT_FX["stable"] = (96, 52, 0.8, 0.5, 0.35, 1.0)
STRUCT_FX["hall"] = (84, 60, 0.8, 0.5, 0.35, 1.0)
STRUCT_FX["granary"] = (60, 56, 0.8, 0.5, 0.30, 1.0)
TOWER_S = 44
SCALE_KINDS = {"house": 1.7, "barn": 1.7, "hut": 1.7, "tent": 1.7, "well": 1.5, "tower": 2.0, "totem": 1.4}
GATE_W = 92

WALL_T = 24
_add_077 = _add

def _add(env, kind, x, y, w=None, h=None):
    if env.get("_skip") and kind in env["_skip"] and not env.get("_mine"):
        return
    return _add_077(env, kind, x, y, w, h)

_settle_structs0_077 = _settle_structs0

def _settle_structs0(env, rnd, stl):
    if stl["type"] == "Watch Post":
        keep = env.get("_skip")
        env["_skip"] = set(k for k in (keep or ()) if k != "tower")
        try:
            return _settle_structs0_077(env, rnd, stl)
        finally:
            env["_skip"] = keep
    return _settle_structs0_077(env, rnd, stl)

_build_field0_077 = build_field0

def build_field0(env, tx, ty, tile):
    env["_skip"] = {"wall", "tower"}
    try:
        return _build_field0_077(env, tx, ty, tile)
    finally:
        env["_skip"] = None

def _mine(env, kind, x, y, w=None, h=None):
    env["_mine"] = True
    try:
        _add_077(env, kind, x, y, w, h)
    finally:
        env["_mine"] = False

def _clear_rect(env, x0, y0, x1, y1, kinds=("house", "barn", "fence", "farm", "well", "stakes", "tent", "hut")):
    keep = []
    for s in env["structs"]:
        if s["kind"] in kinds and s["x"] < x1 and s["x"] + s["w"] > x0 and s["y"] < y1 and s["y"] + s["h"] > y0:
            continue
        keep.append(s)
    env["structs"][:] = keep

def _wall_run(env, x, y, length, horiz, gaps=()):
    # a wall line made of <=70 px pieces; gaps = [(a,b)] along the run that stay open (the gate)
    pos = 0
    while pos < length:
        seg = min(140, length - pos)
        a, b = pos, pos + seg
        for (g0, g1) in gaps:
            if a < g1 and b > g0:
                if a < g0 and b > g0:
                    b = g0
                elif a >= g0 and a < g1:
                    a = g1
        if b - a > 2:
            if horiz:
                _mine(env, "wall", x + a, y, b - a, WALL_T)
            else:
                _mine(env, "wall", x, y + a, WALL_T, b - a)
        pos += seg

def _compound(env, side, x0, y0, x1, y1, gate_sides, gate_w, towers_mid, buildings, lv, name):
    # a walled enclosure. gate_sides: "E"/"W"/"N"/"S". Returns the fort record.
    T = WALL_T
    midx, midy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    gaps = {"N": [], "S": [], "E": [], "W": []}
    for g in gate_sides:
        c = midx if g in "NS" else midy
        gaps[g].append((c - gate_w / 2.0, c + gate_w / 2.0))
    W, H = x1 - x0, y1 - y0
    _wall_run(env, x0, y0, W, True, [(a - x0, b - x0) for a, b in gaps["N"]])
    _wall_run(env, x0, y1 - T, W, True, [(a - x0, b - x0) for a, b in gaps["S"]])
    _wall_run(env, x0, y0, H, False, [(a - y0, b - y0) for a, b in gaps["W"]])
    _wall_run(env, x1 - T, y0, H, False, [(a - y0, b - y0) for a, b in gaps["E"]])
    towers = []
    for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        towers.append((cx - 22, cy - 22))
    for g in gate_sides:
        gx = {"E": x1, "W": x0}.get(g)
        if gx is not None:
            towers.append((gx - 22, midy - gate_w / 2.0 - 44))
            towers.append((gx - 22, midy + gate_w / 2.0))
    if towers_mid:
        towers.append((midx - 22, y0 - 10))
        towers.append((midx - 22, y1 - 34))
    for (tx_, ty_) in towers:
        _mine(env, "tower", tx_, ty_, TOWER_S, TOWER_S)
    g0 = gate_sides[0]
    gate = {"E": (x1 - T / 2.0, midy), "W": (x0 + T / 2.0, midy), "N": (midx, y0 + T / 2.0), "S": (midx, y1 - T / 2.0)}[g0]
    dirv = {"E": (1, 0), "W": (-1, 0), "N": (0, -1), "S": (0, 1)}[g0]
    fort = {"x0": x0 + T, "y0": y0 + T, "x1": x1 - T, "y1": y1 - T, "gate": gate, "dir": dirv, "side": side, "lv": lv,
            "name": name, "box": (x0, y0, x1, y1), "gates": [(g, gaps[g][0]) for g in gate_sides]}
    env.setdefault("forts", []).append(fort)
    # buildings inside, away from the gate lane
    away = -dirv[0]
    for (kind, fx, fy) in buildings:
        bw, bh = STRUCT_FX[kind][0], STRUCT_FX[kind][1]
        px = x0 + T + 8 + fx * (W - 2 * T - 16 - bw)
        py = y0 + T + 8 + fy * (H - 2 * T - 16 - bh)
        if dirv[0] < 0:
            px = x1 - T - 8 - bw - fx * (W - 2 * T - 16 - bw)
        _mine(env, kind, px, py, bw, bh)
    _mine(env, "well", midx - 12, y0 + T + 14)
    # wall-walk posts: along the long edges, every ~34 px, plus every tower
    posts = env.setdefault("posts", [])
    for edge_y in (y0 + T / 2.0, y1 - T / 2.0):
        n = max(2, int((W - 120) // 50))
        for i in range(n):
            px = x0 + 60 + i * (W - 120) / max(1, n - 1)
            if any(a - 12 < px < b + 12 for a, b in gaps["N" if edge_y < midy else "S"]):
                continue
            posts.append({"x": px, "y": edge_y, "kind": "wall", "side": side, "fort": name})
    for edge_x, g in ((x1 - T / 2.0, "E"), (x0 + T / 2.0, "W")):
        n = max(2, int((H - 160) // 50))
        for i in range(n):
            py = y0 + 80 + i * (H - 160) / max(1, n - 1)
            if any(a - 12 < py < b + 12 for a, b in gaps[g]):
                continue
            posts.append({"x": edge_x, "y": py, "kind": "wall", "side": side, "fort": name})
    for (tx_, ty_) in towers:
        posts.append({"x": tx_ + 22, "y": ty_ + 22, "kind": "tower", "side": side, "fort": name})
    return fort

def _tower_posts(env, side):
    posts = env.setdefault("posts", [])
    have = set((round(p["x"]), round(p["y"])) for p in posts)
    for s in env["structs"]:
        if s["kind"] == "tower":
            c = (round(s["x"] + s["w"] / 2.0), round(s["y"] + s["h"] / 2.0))
            if c not in have:
                posts.append({"x": s["x"] + s["w"] / 2.0, "y": s["y"] + s["h"] / 2.0, "kind": "tower", "side": side, "fort": "watch"})

def _prune_overlaps(env):
    # nothing may stand on top of a wall, a tower, a building or another house
    solid = ("house", "barn", "hut", "tent", "well", "totem", "keep", "barracks", "stable", "hall", "granary", "wall", "tower", "wagon")
    keepl = []
    big = [s for s in env["structs"] if s["kind"] in ("wall", "tower", "keep", "barracks", "stable", "hall", "granary")]
    for s in env["structs"]:
        k = s["kind"]
        if k in ("house", "barn", "hut", "tent", "well", "totem", "fence", "stakes", "farm"):
            bad = False
            m = 10 if k not in ("fence", "stakes", "farm") else 2
            for o in big + keepl:
                if o is s or o["kind"] in ("fence", "stakes", "farm"):
                    continue
                if s["x"] < o["x"] + o["w"] + m and o["x"] < s["x"] + s["w"] + m and s["y"] < o["y"] + o["h"] + m and o["y"] < s["y"] + s["h"] + m:
                    bad = True
                    break
            if bad:
                continue
        keepl.append(s)
    env["structs"][:] = keepl

_build_field_077 = build_field

def build_field(env, tx, ty, tile):
    kind = _build_field_077(env, tx, ty, tile)
    for st_ in env["structs"]:
        f_ = SCALE_KINDS.get(st_["kind"])
        if f_:
            cxx, cyy = st_["x"] + st_["w"] / 2.0, st_["y"] + st_["h"] / 2.0
            st_["w"] *= f_
            st_["h"] *= f_
            st_["x"], st_["y"] = cxx - st_["w"] / 2.0, cyy - st_["h"] / 2.0
    env["forts"] = []
    env["posts"] = []
    t = territories[ty][tx]
    owner = t["owner"]
    side = "player" if owner == 1 else "enemy"
    mid = WORLD_H / 2.0
    stl = t.get("settle") if owner == 1 else None
    env["_mine"] = False
    if kind == "castle":
        env["gates"] = []
        x1 = FOX + 760
        _clear_rect(env, x1 - 420, mid - 250, x1 + 40, mid + 250)
        _compound(env, "enemy", x1 - 380, mid - 225, x1, mid + 225, "W", GATE_W, True,
                  [("keep", 0.0, 0.5), ("barracks", 0.5, 0.0), ("stable", 0.5, 1.0), ("hall", 0.9, 0.12)], 3, "CASTLE")
    elif stl and stl["type"] == "Fort":
        lv = stl["level"]
        w, h = 300 + 40 * lv, 340 + 72 * lv
        x0 = FOX + 290
        _clear_rect(env, x0 - 20, mid - h / 2.0 - 20, x0 + w + 20, mid + h / 2.0 + 20, ("house", "barn", "fence", "farm", "well", "stakes", "tent", "hut"))
        _compound(env, "player", x0, mid - h / 2.0, x0 + w, mid + h / 2.0, "E", GATE_W, lv >= 2,
                  [("barracks", 0.0, 0.0), ("hall", 0.0, 1.0)] + ([("keep", 0.0, 0.5)] if lv >= 2 else []), lv, "FORT")
        env["gates"] = []
    elif stl and stl["type"] == "Watch Post":
        _tower_posts(env, "player")
    elif owner == 1 and blevels["Walls"] > 0:
        # the village walls itself in: a palisade ring with a gate to the west and east
        cx, cy = FOX + 500, FOY + 260
        _clear_rect(env, cx - 285, cy - 205, cx + 285, cy + 205, ("fence", "stakes", "farm", "barn"))
        x0, y0, x1, y1 = cx - 280, cy - 200, cx + 280, cy + 200
        f = _compound(env, "player", x0, y0, x1, y1, "WE" if blevels["Walls"] >= 2 else "E", GATE_W, False, [], blevels["Walls"], "VILLAGE")
        f["village"] = True
        env["posts"] = [p for p in env["posts"] if p["kind"] == "tower"]
    elif owner == 1 and blevels["Watchtower"] > 0:
        for k in range(int(clamp(blevels["Watchtower"], 0, 3))):
            _mine(env, "tower", FOX + 560 + (k % 2) * 90, FOY + 120 + k * 130, TOWER_S, TOWER_S)
        _tower_posts(env, "player")
    _prune_overlaps(env)
    env["houses"] = [(s["x"], s["y"], s["w"], s["h"]) for s in env["structs"] if s["kind"] in ("house", "hut")]
    env["village_kind"] = kind if ("village" in kind or "hamlet" in kind) else None
    return kind
# ===== 0.7.7 garrisons, villagers and their behaviour =====
GARRISON_KIT = {"armor": (3, 1), "helm": (2, 1), "shield": (2, 1), "weapon": (2, 1)}

def garrison_unit(b, side, kind, x, y, role, rank=2):
    u = Soldier(side, kind, x, y, 1.0, 1.0, 1.0, rank, GARRISON_KIT if kind != "Archers" else None)
    u.x, u.y = float(x), float(y)
    u.home = (float(x), float(y))
    u.role = role
    u.name = gen_name()
    u.look = make_look()
    u.uid = len(b["units"])
    u.charge = False
    u.garrison = True
    if kind == "Archers":
        u.range *= 1.3                                   # shooting down from a wall carries further
        u.ammo = 140                                     # the armoury is at hand
    d = 1 if side == "player" else -1
    u.face = d if role != "post" else d
    b["units"].append(u)
    return u

def setup_garrison(b):
    env = b.get("env") or {}
    forts, posts = env.get("forts") or [], env.get("posts") or []
    if not forts and not posts:
        return
    n = 0
    for f in forts:
        side = f["side"]
        lv = f["lv"]
        gx, gy = f["gate"]
        dx, dy = f["dir"]
        castle = f["name"] == "CASTLE"
        village = f.get("village")
        if village:
            continue
        n_arch = 12 if castle else (6, 10, 14)[min(2, max(0, lv - 1))]
        mine = [p for p in posts if p["fort"] == f["name"] and p["side"] == side and p["kind"] == "wall"]
        random.shuffle(mine)
        for p in mine[:n_arch]:
            garrison_unit(b, side, "Archers", p["x"], p["y"], "post")
            n += 1
        ng = 6 if castle else 2 + 2 * lv
        for i in range(ng):                                # gate guard just inside the gate
            off = (i - (ng - 1) / 2.0) * 11.0
            garrison_unit(b, side, "Spearmen", gx - dx * 60 - dy * off * 2.0, gy - dy * 60 + dx * off * 2.0, "guard")
        ny = 10 if castle else 3 + 3 * lv
        cx, cy = (f["x0"] + f["x1"]) / 2.0, (f["y0"] + f["y1"]) / 2.0
        for i in range(ny):                                # a yard force that sallies when the enemy is near
            garrison_unit(b, side, "Infantry", cx - dx * 70 + random.uniform(-50, 50), cy + random.uniform(-110, 110), "yard")
    vt = 0
    cap = 2 * int(clamp(blevels["Watchtower"], 0, 3))
    for p in posts:
        if p["kind"] != "tower":
            continue
        if p["fort"] in ("CASTLE", "FORT"):
            garrison_unit(b, p["side"], "Archers", p["x"], p["y"], "post")      # every tower is manned
            n += 1
        elif p["fort"] == "watch":
            garrison_unit(b, p["side"], "Archers", p["x"], p["y"], "post")
            n += 1
        elif p["fort"] == "VILLAGE" and vt < cap:
            vt += 1
            garrison_unit(b, p["side"], "Archers", p["x"], p["y"], "post")
            n += 1
    for u in b["units"]:                                   # nobody starts inside a building
        if getattr(u, "garrison", False) and getattr(u, "role", "") != "post":
            nx, ny = nav_snap(b, u.x, u.y, False)
            u.x, u.y = nx, ny
            u.home = (nx, ny)
    b["garrison_n"] = len(b["units"])

def garrison_ai(u, b, dt, foes, t):
    role = u.role
    u.timer -= dt
    u.retarget -= dt
    if role == "post":
        px, py = u.home
        u.x, u.y = px, py
        if u.target is None or not u.target.alive or u.retarget <= 0:
            u.retarget = 0.45 + random.random() * 0.3
            best, bd = None, (u.range * 1.0) ** 2
            for f in foes:
                d2 = (f.x - px) ** 2 + (f.y - py) ** 2
                if d2 < bd:
                    best, bd = f, d2
            u.target = best
        tg = u.target
        if tg is not None and tg.alive:
            u.face = 1 if tg.x >= u.x else -1
            if u.timer <= 0 and (tg.x - u.x) ** 2 + (tg.y - u.y) ** 2 <= u.range ** 2:
                u.timer = u.cd
                shoot(u, tg, b)
                if b["arrows"]:
                    b["arrows"][-1]["dst"] = tg
        return
    aggro, leash = (95.0, 150.0) if role == "guard" else (150.0, 280.0)
    hx, hy = u.home
    if u.target is None or not u.target.alive or u.retarget <= 0:
        u.retarget = 0.5 + random.random() * 0.3
        best, bd = None, aggro ** 2
        for f in foes:
            d2 = (f.x - hx) ** 2 + (f.y - hy) ** 2
            if d2 < bd:
                best, bd = f, d2
        u.target = best
    tg = u.target
    if tg is not None and tg.alive and math.hypot(u.x - hx, u.y - hy) < leash:
        dist = math.hypot(tg.x - u.x, tg.y - u.y)
        u.face = 1 if tg.x >= u.x else -1
        if dist > u.range + 6.0:
            move_to(u, tg.x, tg.y, u.speed, dt)
        elif u.timer <= 0:
            u.timer = u.cd
            u.swing = 0.2
            u.swing_dir = ((tg.x - u.x) / (dist or 1), (tg.y - u.y) / (dist or 1))
            hit(tg, u.dmg, u, b, False)
    else:
        u.target = None
        if math.hypot(u.x - hx, u.y - hy) > 4.0:
            move_to(u, hx, hy, u.speed, dt)

_soldier_ai_077 = soldier_ai

def soldier_ai(u, b, dt, foes, t):
    if getattr(u, "role", None) in ("post", "guard", "yard"):
        garrison_ai(u, b, dt, foes, t)
        return
    return _soldier_ai_077(u, b, dt, foes, t)

# garrison units belong to no regiment: keep them out of rout and pulled-back logic
_start_battle_077 = start_battle

def start_battle(tx, ty, relief=False, scn=None, headless=False):
    r = _start_battle_077(tx, ty, relief, scn, headless)
    b = battle
    if headless or b is None or b.get("garrisoned"):
        return r
    b["garrisoned"] = True
    try:
        setup_garrison(b)
    except Exception as e:
        print("garrison", e)
    try:
        setup_villagers(b)
    except Exception as e:
        print("villagers", e)
    return r

# ---- residents ----
def setup_villagers(b):
    env = b.get("env") or {}
    hs = env.get("houses") or []
    b["res"] = []
    if not env.get("village_kind") and not any(f.get("village") for f in env.get("forts") or []):
        return
    rnd = random.Random(len(hs) * 31 + 7)
    for (x, y, w, h) in hs[:14]:
        for k in range(1 if rnd.random() < 0.5 else 2):
            b["res"].append({"x": x + w / 2.0 + rnd.uniform(-10, 10), "y": y + h + 8 + rnd.uniform(0, 14), "dx": x + w / 2.0, "dy": y + h + 3,
                             "tx": x + w / 2.0, "ty": y + h + 20, "hid": 0.0, "wom": rnd.random() < 0.5, "col": rnd.choice(
                (( 150, 70, 60), (70, 100, 150), (110, 130, 70), (150, 120, 60), (120, 80, 130))), "t": rnd.random() * 3, "ph": rnd.random() * 6})

def update_villagers(b, dt):
    res = b.get("res")
    if not res:
        return
    b["res_t"] = b.get("res_t", 0.0) + dt
    if b["res_t"] < 0.25:
        return
    dt = b["res_t"]
    b["res_t"] = 0.0
    us = b["units"]
    for v in res:
        near = 1e9
        for u in us:
            if u.alive and not u.support:
                d2 = (u.x - v["x"]) ** 2 + (u.y - v["y"]) ** 2
                if d2 < near:
                    near = d2
        if v["hid"] > 0:
            if near > 150.0 ** 2:
                v["hid"] -= dt
            else:
                v["hid"] = 5.0
            if v["hid"] <= 0:
                v["hid"] = 0.0
            continue
        if near < 100.0 ** 2:
            dxx, dyy = v["dx"] - v["x"], v["dy"] - v["y"]
            d = math.hypot(dxx, dyy)
            if d < 6.0:
                v["hid"] = 5.0                              # inside the house
            else:
                sp = 60.0 * dt
                v["x"] += dxx / d * min(d, sp)
                v["y"] += dyy / d * min(d, sp)
            continue
        v["t"] -= dt
        if v["t"] <= 0:
            v["t"] = random.uniform(2.0, 5.0)
            v["tx"] = v["dx"] + random.uniform(-26, 26)
            v["ty"] = v["dy"] + random.uniform(6, 30)
        dxx, dyy = v["tx"] - v["x"], v["ty"] - v["y"]
        d = math.hypot(dxx, dyy)
        if d > 1.5:
            sp = 14.0 * dt
            v["x"] += dxx / d * min(d, sp)
            v["y"] += dyy / d * min(d, sp)

_battle_step_077 = battle_step

def battle_step(b, dt):
    _battle_step_077(b, dt)
    if b.get("res"):
        update_villagers(b, dt)

def draw_villagers(b):
    z = cam["zoom"]
    for v in b.get("res") or ():
        if v["hid"] > 0:
            continue
        sx, sy = w2s(v["x"], v["y"])
        if sx < FIELD.left - 10 or sx > FIELD.right + 10 or sy < FIELD.top or sy > FIELD.bottom:
            continue
        ix, iy = int(sx), int(sy)
        r = max(2, int(4 * z))
        if v["wom"]:
            pygame.draw.polygon(canvas, v["col"], [(ix, iy - r), (ix - r, iy + r), (ix + r, iy + r)])
        else:
            pygame.draw.rect(canvas, v["col"], (ix - r // 2, iy - r // 2, r, r + r // 2))
        pygame.draw.circle(canvas, (226, 194, 156), (ix, iy - r - max(1, r // 2)), max(1, r // 2 + 1))

_draw_structs_077 = draw_structs

def draw_structs(env, low):
    _draw_structs_077(env, low)
    b = battle
    if b is not None and b.get("env") is env:
        draw_villagers(b)
        draw_stronghold_labels(env)
# ===== 0.7.7 structure art: obvious at first glance =====
_draw_struct_fancy_077 = draw_struct_fancy

def _roof(r, col, flip=False):
    # a pitched roof seen from above: two shaded halves and a ridge
    if r.w >= r.h:
        top = pygame.Rect(r.x, r.y, r.w, r.h // 2)
        bot = pygame.Rect(r.x, r.y + r.h // 2, r.w, r.h - r.h // 2)
        pygame.draw.rect(canvas, _lt(col, 1.12), top)
        pygame.draw.rect(canvas, _lt(col, 0.82), bot)
        pygame.draw.line(canvas, _lt(col, 0.6), (r.x, r.centery), (r.right, r.centery), 2)
    else:
        l = pygame.Rect(r.x, r.y, r.w // 2, r.h)
        rr = pygame.Rect(r.x + r.w // 2, r.y, r.w - r.w // 2, r.h)
        pygame.draw.rect(canvas, _lt(col, 1.12), l)
        pygame.draw.rect(canvas, _lt(col, 0.82), rr)
        pygame.draw.line(canvas, _lt(col, 0.6), (r.centerx, r.y), (r.centerx, r.bottom), 2)
    pygame.draw.rect(canvas, _lt(col, 0.45), r, 1)

def draw_struct_fancy(k, r, s):
    z = cam["zoom"]
    if k == "wall":
        horiz = r.w >= r.h
        pygame.draw.rect(canvas, (146, 144, 136), r)
        pygame.draw.rect(canvas, (96, 96, 92), r, 1)
        n = max(1, (r.w if horiz else r.h) // 8)
        for i in range(n):                                      # stonework courses
            if horiz:
                x = r.x + i * 8
                pygame.draw.line(canvas, (120, 118, 112), (x, r.y), (x, r.bottom), 1)
            else:
                y = r.y + i * 8
                pygame.draw.line(canvas, (120, 118, 112), (r.x, y), (r.right, y), 1)
        if horiz:
            pygame.draw.line(canvas, (176, 174, 166), (r.x, r.y + 1), (r.right, r.y + 1), 1)
            for i in range(0, r.w, 8):                          # battlements on both faces
                pygame.draw.rect(canvas, (166, 164, 156), (r.x + i, r.y - 3, 4, 3))
                pygame.draw.rect(canvas, (166, 164, 156), (r.x + i + 4, r.bottom, 4, 3))
        else:
            pygame.draw.line(canvas, (176, 174, 166), (r.x + 1, r.y), (r.x + 1, r.bottom), 1)
            for i in range(0, r.h, 8):
                pygame.draw.rect(canvas, (166, 164, 156), (r.x - 3, r.y + i, 3, 4))
                pygame.draw.rect(canvas, (166, 164, 156), (r.right, r.y + i + 4, 3, 4))
        return True
    if k == "tower":
        c = r.center
        rad = max(6, r.w // 2 + 2)
        pygame.draw.circle(canvas, (86, 86, 84), c, rad + 2)
        pygame.draw.circle(canvas, (150, 148, 140), c, rad)
        pygame.draw.circle(canvas, (124, 122, 116), c, max(3, rad - 4))
        for a in range(0, 360, 45):                              # crenellations all round
            px = c[0] + math.cos(math.radians(a)) * rad
            py = c[1] + math.sin(math.radians(a)) * rad
            pygame.draw.rect(canvas, (182, 180, 170), (int(px) - 1, int(py) - 1, 3, 3))
        pygame.draw.line(canvas, (230, 230, 220), (c[0], c[1]), (c[0], c[1] - rad - 5), 1)
        pygame.draw.polygon(canvas, (190, 60, 50) if s.get("styp") is None else (90, 150, 190),
                            [(c[0], c[1] - rad - 5), (c[0] + 7, c[1] - rad - 3), (c[0], c[1] - rad - 1)])
        return True
    if k == "keep":
        pygame.draw.rect(canvas, (96, 96, 94), r.inflate(4, 4))
        pygame.draw.rect(canvas, (150, 148, 140), r)
        inner = r.inflate(-12, -12)
        pygame.draw.rect(canvas, (124, 122, 116), inner)
        for cx_, cy_ in ((r.x, r.y), (r.right, r.y), (r.x, r.bottom), (r.right, r.bottom)):
            pygame.draw.rect(canvas, (172, 170, 162), (cx_ - 5, cy_ - 5, 10, 10))
            pygame.draw.rect(canvas, (86, 86, 84), (cx_ - 5, cy_ - 5, 10, 10), 1)
        pygame.draw.rect(canvas, (196, 156, 60), (inner.centerx - 4, inner.centery - 6, 8, 12))
        pygame.draw.line(canvas, (230, 230, 220), (inner.centerx, inner.centery - 6), (inner.centerx, inner.y - 10), 2)
        pygame.draw.polygon(canvas, (200, 50, 46), [(inner.centerx, inner.y - 10), (inner.centerx + 10, inner.y - 6), (inner.centerx, inner.y - 2)])
        return True
    if k == "barracks":
        _roof(r, (96, 100, 112))
        for i in range(3):
            pygame.draw.rect(canvas, (60, 50, 40), (r.x + 6 + i * (r.w // 3), r.bottom - 5, 5, 5))
        return True
    if k == "stable":
        _roof(r, (130, 96, 58))
        pygame.draw.rect(canvas, (214, 190, 80), (r.right - 10, r.y + 3, 8, r.h - 6))
        return True
    if k == "hall":
        _roof(r, (150, 70, 56))
        pygame.draw.rect(canvas, (70, 50, 34), (r.centerx - 3, r.bottom - 6, 6, 6))
        return True
    if k == "granary":
        pygame.draw.circle(canvas, (200, 176, 96), r.center, max(6, r.w // 2))
        pygame.draw.circle(canvas, (150, 124, 60), r.center, max(6, r.w // 2), 2)
        pygame.draw.circle(canvas, (170, 140, 70), r.center, max(2, r.w // 5))
        return True
    return _draw_struct_fancy_077(k, r, s)

def draw_stronghold_labels(env):
    z = cam["zoom"]
    for f in env.get("forts") or ():
        x0, y0, x1, y1 = f["box"]
        gx, gy = f["gate"]
        # gate: an open timber door and a dirt apron so the way in is obvious
        dx, dy = f["dir"]
        for (g, (a, b2)) in f["gates"]:
            if g in "EW":
                gxx = x1 if g == "E" else x0
                rr = _srect(gxx - 6, a, 12, b2 - a)
                pygame.draw.rect(canvas, (120, 100, 66), _srect(gxx - 6 + (14 if g == "E" else -34), a, 20, b2 - a))
                pygame.draw.rect(canvas, (92, 66, 40), rr)
                pygame.draw.line(canvas, (50, 40, 30), (rr.x, rr.y), (rr.x, rr.bottom), 3)
                pygame.draw.line(canvas, (50, 40, 30), (rr.right, rr.y), (rr.right, rr.bottom), 3)
        cx, cy = [int(v) for v in w2s((x0 + x1) / 2.0, y0 - 18)]
        if FIELD.left - 60 < cx < FIELD.right + 60 and FIELD.top - 20 < cy < FIELD.bottom + 20:
            col = (120, 170, 235) if f["side"] == "player" else (235, 110, 100)
            lab = f["name"] if f["name"] != "FORT" else "FORT L%d" % f["lv"]
            tw = 7 * len(lab) + 12
            pygame.draw.rect(canvas, (24, 24, 22), (cx - tw // 2, cy - 7, tw, 15), border_radius=4)
            pygame.draw.rect(canvas, col, (cx - tw // 2, cy - 7, tw, 15), 1, border_radius=4)
            draw_text(lab, cx - tw // 2 + 6, cy - 8, col, TINY)
    for p in env.get("posts") or ():
        if p["fort"] == "watch":
            sx, sy = [int(v) for v in w2s(p["x"], p["y"] - 26)]
            if FIELD.left < sx < FIELD.right and FIELD.top < sy < FIELD.bottom:
                col = (120, 170, 235) if p["side"] == "player" else (235, 110, 100)
                draw_text("WATCHTOWER", sx - 36, sy, col, TINY)
# ===== 0.7.7 sound: layered noise, resonant metal and brass instead of bare tones =====
class _LP:
    def __init__(self, a):
        self.a = a
        self.s = 0.0

    def __call__(self, x):
        self.s += self.a * (x - self.s)
        return self.s

def _rn():
    return random.random() * 2.0 - 1.0

def _render(dur, fn, vol=0.7, rev=0.0, tail=0.0):
    rate = audio["rate"]
    n = int(rate * dur)
    xs = [fn(i / float(rate)) for i in range(n)]
    if rev > 0.0:
        d1, d2, d3 = int(rate * 0.029), int(rate * 0.061), int(rate * 0.107)
        ys = xs + [0.0] * (d3 + 1)
        for i in range(n):
            v = xs[i]
            if v:
                ys[i + d1] += v * rev
                ys[i + d2] += v * rev * 0.6
                ys[i + d3] += v * rev * 0.35
        xs = ys
    peak = max(0.001, max(abs(v) for v in xs))
    k = vol * 30000.0 / peak
    m = len(xs)
    fade = int(rate * 0.004)
    buf = array.array("h")
    for i in range(m):
        v = xs[i] * k
        if i < fade:
            v *= i / float(fade)
        elif i > m - fade:
            v *= (m - i) / float(fade)
        s = int(max(-32000.0, min(32000.0, v)))
        buf.append(s)
        if audio["ch"] == 2:
            buf.append(s)
    return pygame.mixer.Sound(buffer=buf.tobytes())

def _modal(t, parts, rnd_det):
    v = 0.0
    for (f, a, dk) in parts:
        v += a * math.sin(6.2831853 * f * rnd_det * t) * math.exp(-t * dk)
    return v

def _s_impact(surface, weapon, var):
    rnd = random.Random(var * 131 + len(surface) * 7 + len(weapon))
    det = 1.0 + 0.05 * (rnd.random() - 0.5) * 2
    wp = {"blade": 1.0, "spear": 0.85, "arrow": 1.2}[weapon]
    e = math.exp
    if surface == "flesh":
        lp, lp2 = _LP(0.06), _LP(0.22)
        ph = [0.0]
        f0 = 105.0 * wp * det
        def fn(t):
            ph[0] += 6.2831853 * f0 * (0.55 + 0.45 * e(-t * 40)) / 22050.0
            n = _rn()
            a = lp(n)
            thud = math.sin(ph[0]) * e(-t * 24)
            slap = (lp2(n) - a) * e(-t * 75)
            shk = (n - lp2(n)) * e(-t * 110) * (0.5 if weapon == "blade" else 0.2)
            return thud * 0.8 + a * e(-t * 28) * 2.0 + slap * 0.9 + shk * 0.35
        return _render(0.16, fn, 0.8, 0.12)
    if surface == "wood":
        parts = [(190, 0.9, 32), (330, 0.7, 40), (510, 0.45, 58)]
        hp = _LP(0.3)
        def fn(t):
            n = _rn()
            return _modal(t, parts, det * wp) + (n - hp(n)) * e(-t * 110) * 0.7
        return _render(0.15, fn, 0.8, 0.1)
    if surface == "mail":
        parts = [(1900, 0.2, 30), (2750, 0.15, 34), (3900, 0.1, 40)]
        lp = _LP(0.5)
        def fn(t):
            n = _rn()
            rat = 0.6 + 0.4 * math.sin(t * 260 * det)
            return (n - lp(n)) * e(-t * 17) * rat * 0.9 + _modal(t, parts, det * wp) * 0.8 + math.sin(6.28 * 90 * t) * e(-t * 30) * 0.4
        return _render(0.22, fn, 0.75, 0.14)
    parts = [(640, 1.0, 8), (1130, 0.8, 11), (1710, 0.55, 14), (2360, 0.4, 18)]
    lp = _LP(0.6)
    def fn(t):
        n = _rn()
        return _modal(t, parts, det * wp) * 0.55 + (n - lp(n)) * e(-t * 140) * 0.6
    return _render(0.42, fn, 0.75, 0.18)

def _s_brass(notes, vol=0.55, rev=0.3, bright=1.0):
    # notes: [(start, end, f0, f1)]. A few harmonics, a slow attack, vibrato and breath.
    end = max(n[1] for n in notes) + 0.15
    lp = _LP(0.2)
    ph = [0.0]
    def fn(t):
        v = 0.0
        for (a, b, f0, f1) in notes:
            if a <= t < b:
                x = (t - a) / max(0.01, b - a)
                f = (f0 + (f1 - f0) * x) * (1.0 + 0.006 * math.sin(6.2832 * 5.4 * t))
                env = min(1.0, (t - a) / 0.11) * min(1.0, (b - t) / 0.12)
                ph[0] += 6.2831853 * f / 22050.0
                br = 0.45 + 0.55 * min(1.0, (t - a) / 0.25) * bright
                s = math.sin(ph[0]) + 0.6 * br * math.sin(2 * ph[0]) + 0.42 * br * math.sin(3 * ph[0]) + 0.28 * br * math.sin(4 * ph[0]) + 0.16 * br * math.sin(5 * ph[0]) + 0.09 * br * math.sin(6 * ph[0])
                v += (s * 0.5 + lp(_rn()) * 0.18) * env
        return v
    return _render(end, fn, vol, rev)

def _s_drum(times, freq, vol=0.85, rev=0.35):
    lp = _LP(0.12)
    ph = {}
    def fn(t):
        v = 0.0
        for k, t0 in enumerate(times):
            if t >= t0:
                x = t - t0
                if x < 0.9:
                    f = freq * (0.55 + 0.45 * math.exp(-x * 20))
                    v += (math.sin(6.2831853 * f * x) * math.exp(-x * 8.5) + lp(_rn()) * math.exp(-x * 45) * 1.4) * (1.0 - 0.04 * k)
        return v
    return _render(max(times) + 0.9, fn, vol, rev)

def _s_gallop(vol=0.6):
    beats = [0.0, 0.11, 0.2, 0.46, 0.57, 0.66]
    lp, hp = _LP(0.14), _LP(0.5)
    def fn(t):
        v = 0.0
        for t0 in beats:
            if t >= t0:
                x = t - t0
                if x < 0.2:
                    n = _rn()
                    v += lp(n) * math.exp(-x * 38) * 1.5 + math.sin(6.2832 * 85 * x) * math.exp(-x * 32) * 0.7 + (n - hp(n)) * math.exp(-x * 120) * 0.25
        return v
    return _render(0.9, fn, vol, 0.25)

def _s_swish(dur, f_lo, f_hi, vol, rev=0.2, seed=1):
    rnd = random.Random(seed)
    l1, l2 = _LP(0.3), _LP(0.05)
    def fn(t):
        x = t / dur
        a = f_lo + (f_hi - f_lo) * math.sin(3.1416 * x)
        l1.a = a
        n = _rn()
        return (l1(n) - l2(n)) * math.sin(3.1416 * x) ** 1.5 * 2.0
    return _render(dur, fn, vol, rev)

def build_sounds4():
    snd = audio["sounds"]
    var = audio["var"] = {}
    for surface in ("flesh", "wood", "mail", "plate"):
        for weapon in ("blade", "spear", "arrow"):
            vs = [_s_impact(surface, weapon, k) for k in range(2)]
            var[weapon + "_" + surface] = vs
            snd[weapon + "_" + surface] = vs[0]
    snd["m_CHARGE"] = _s_brass([(0.0, 1.3, 150, 196), (0.0, 1.3, 225, 294)], 0.55, 0.35, 1.0)
    snd["m_RETREAT"] = _s_brass([(0.0, 1.2, 294, 196)], 0.5, 0.35, 0.6)
    snd["m_ADVANCE"] = _s_brass([(0.0, 0.3, 196, 196), (0.35, 0.8, 262, 262)], 0.5, 0.3, 0.8)
    snd["m_FLANK"] = _s_brass([(0.0, 0.18, 262, 262), (0.22, 0.4, 262, 262), (0.45, 0.95, 330, 330)], 0.5, 0.3, 0.9)
    snd["horn_backup"] = _s_brass([(0.0, 0.25, 196, 196), (0.3, 0.55, 262, 262), (0.6, 1.3, 330, 330)], 0.55, 0.35, 0.9)
    snd["victory"] = _s_brass([(0.0, 0.3, 262, 262), (0.35, 0.65, 330, 330), (0.7, 1.5, 392, 392)], 0.55, 0.4, 1.0)
    snd["defeat"] = _s_brass([(0.0, 1.6, 196, 98)], 0.5, 0.4, 0.4)
    snd["recruit"] = _s_brass([(0.0, 0.14, 262, 262), (0.18, 0.4, 330, 330)], 0.45, 0.2, 0.8)
    snd["m_HOLD"] = snd["m_SHIELD WALL"] = _s_drum([0.0, 0.32, 0.64], 78)
    snd["heartbeat"] = _s_drum([0.0, 0.33], 58, 0.9, 0.25)
    snd["gallop"] = _s_gallop()
    snd["volley"] = _s_swish(0.7, 0.25, 0.45, 0.75, 0.3, 4)
    snd["whoosh"] = _s_swish(0.16, 0.2, 0.4, 0.5, 0.1, 9)
    lp = _LP(0.4)
    snd["flap"] = _render(0.2, lambda t: lp(_rn()) * (0.5 + 0.5 * math.sin(t * 90)) * math.exp(-t * 20), 0.45, 0.05)
    parts = [(2100, 0.6, 12), (3300, 0.4, 16), (4700, 0.3, 20)]
    l2 = _LP(0.5)
    snd["parry"] = _render(0.32, lambda t: _modal(t, parts, 1.0) * 0.6 + (lambda n: n - l2(n))(_rn()) * math.exp(-t * 90) * 0.5, 0.6, 0.15)
    wl = _LP(0.1)
    snd["block"] = _render(0.2, lambda t: math.sin(6.28 * 140 * t) * math.exp(-t * 30) + wl(_rn()) * math.exp(-t * 60) * 2.0 + _modal(t, [(260, 0.5, 40), (420, 0.3, 50)], 1.0) * 0.4, 0.8, 0.12)
    cl = _LP(0.08)
    snd["crit"] = _render(0.32, lambda t: math.sin(6.28 * 62 * t) * math.exp(-t * 16) + cl(_rn()) * math.exp(-t * 26) * 2.0 + (_rn() * math.exp(-t * 150)) * 0.4, 0.85, 0.2)
    snd["ring"] = _render(1.6, lambda t: (math.sin(6.28 * 3100 * t) + 0.5 * math.sin(6.28 * 4650 * t)) * 0.2 * math.exp(-t * 2.2), 0.4, 0.0)
    tl = _LP(0.025)
    tc = _LP(0.3)
    snd["thunder"] = _render(2.4, lambda t: (tl(_rn()) * 3.0 + (_rn() - tc(_rn())) * math.exp(-t * 30) * 0.5) * math.exp(-t * 1.4) * min(1.0, t * 10), 0.8, 0.3)
    rl, rh = _LP(0.5), _LP(0.08)
    snd["rain"] = _render(2.2, lambda t: (lambda n: rl(n) - rh(n))(_rn()) * 1.4 * min(1.0, t * 6) * min(1.0, (2.2 - t) * 6), 0.4, 0.0)
    cr1, cr2, cm = _LP(0.09), _LP(0.03), _LP(0.18)
    def roar(t):
        n = _rn()
        am = 0.55 + 0.45 * math.sin(t * 2.3 + 1.0 * math.sin(t * 5.1))
        return (cr1(n) - cr2(n)) * am * 2.0 + (cm(_rn()) - cr1(n)) * 0.25 * am
    snd["roar"] = _render(3.0, roar, 0.5, 0.2)
    kl = _LP(0.4)
    snd["build"] = _render(0.45, lambda t: _modal(t, [(210, 0.9, 30), (340, 0.6, 38)], 1.0) + (lambda n: n - kl(n))(_rn()) * math.exp(-t * 120) * 0.5, 0.65, 0.12)
    snd["coin"] = _render(0.45, lambda t: _modal(t, [(2090, 0.7, 11), (3140, 0.4, 14), (4180, 0.2, 18)], 1.0), 0.4, 0.15)
    ck = _LP(0.4)
    snd["click"] = _render(0.05, lambda t: (lambda n: n - ck(n))(_rn()) * math.exp(-t * 150) * 0.6 + math.sin(6.28 * 900 * t) * math.exp(-t * 100) * 0.3, 0.45, 0.0)

_init_audio_077 = init_audio

def init_audio():
    first = not audio["ready"]
    _init_audio_077()
    if first and audio["ok"]:
        try:
            build_sounds4()           # the 0.7.7 set replaces the older tones name by name
        except Exception as e:
            print("sound4", e)

_play_sound_077 = play_sound

def play_sound(name, vol=1.0):
    vs = audio.get("var", {}).get(name)
    if vs and settings["sound"] and audio["ok"] and not mute_sim:
        s = random.choice(vs)
        try:
            s.set_volume(clamp(vol * settings.get("sfx_vol", 100) / 100.0, 0.0, 1.0))
            s.play()
        except Exception:
            pass
        return
    return _play_sound_077(name, vol)

_flush_sfx_077 = flush_sfx

def flush_sfx(b):
    _flush_sfx_077(b)
    if len(b["units"]) > 40 and not battle_paused and b["t"] > 6.0 and b["t"] - b.get("roar_t", -9.0) > 3.4:
        live = min(60, sum(1 for u in b['units'][:300] if u.alive and getattr(u, 'target', None) is not None))
        if live >= 6:
            b["roar_t"] = b["t"]
            play_sound("roar", clamp(live / 90.0, 0.15, 0.5) * (0.5 + 0.5 * zoom_loudness() + 0.3))
# ===== 0.7.7 Total War style level of detail: far-from-contact units think less often =====
_update_soldier_077 = update_soldier
LOD_MIN_UNITS = 220

def update_soldier(u, b, dt, foes, t):
    if len(b["units"]) >= LOD_MIN_UNITS and t > DEPLOY_TIME + 1.0 and not b.get("pvp") and not b["over"]:
        tg = u.target
        if tg is not None and u.state == "fight" and not u.support and not getattr(u, "garrison", False) \
                and u.down <= 0.0 and u.stun <= 0.0 and u.swing <= 0.0 and u.hurt <= 0.0 and not u.leader \
                and u.kind != "Commander" and tg.alive:
            dx = tg.x - u.x
            dy = tg.y - u.y
            d2 = dx * dx + dy * dy
            lim = 220.0 if u.kind == "Cavalry" else 160.0
            if d2 > lim * lim:
                every = 3 if d2 > 520.0 * 520.0 else 2
                if not hasattr(u, "_lc"):
                    u._lc = getattr(u, "uid", 0)
                u._lc += 1
                u._ldt = getattr(u, "_ldt", 0.0) + dt
                if u._lc % every != 0:
                    return
                dt = u._ldt
                u._ldt = 0.0
    u._ldt = 0.0
    return _update_soldier_077(u, b, dt, foes, t)

# ==================== 0.6.0 LAN MULTIPLAYER ====================
# One phone hosts. Every phone plays its own kingdom (economy, army, battles against
# neutral lands); the host owns the shared map: who owns each land, capitals, diplomacy,
# bots and who has been eliminated. A fight between two players runs on the attacker's phone
# and is streamed live to the defender.
import socket

MP_PORT = 47601
MP_DISC = 47600
MP_PACE = 2.0                  # the economy runs this much faster in a versus match
MP_BOT_WAR = 150.0             # seconds before bots start declaring war
MP_COLORS = [(67, 112, 166), (166, 62, 49), (60, 150, 80), (200, 160, 40)]
MP_CAPS = {2: [(0, 1), (8, 4)], 3: [(0, 1), (8, 1), (4, 5)], 4: [(0, 0), (8, 0), (0, 5), (8, 5)]}
MP_BOT_NAMES = ["Warlord Brannock", "Queen Ysolde", "Baron Haldor", "Khan Tereg"]
MP_START = {"Gold": 400, "Food": 300, "Wood": 200, "Stone": 150, "Iron Ore": 80}

mp = {"on": False, "screen": "menu", "role": None, "slot": 0, "slots": [], "links": [],
      "link": None, "lsock": None, "usock": None, "found": {}, "ip_text": "", "name": "",
      "seed": 0, "own": [], "bstr": {}, "rel": {}, "alive": [], "elapsed": 0.0, "pl": [],
      "props": [], "trades": [], "offers": {}, "over": None, "pvp": None, "spec": None,
      "snap_t": 0.0, "state_t": 0.0, "world_t": 0.0, "bots": {}, "invading": {}, "next_id": 1,
      "dead_me": False, "diplo": {"sel": 1, "trade": False, "give": {}, "want": {}},
      "pend": None, "log": [], "disc_t": 0.0, "err": ""}

# ---------- transport ----------

class Link:
    def __init__(self, sock):
        self.s = sock
        self.s.setblocking(False)
        self.buf = b""
        self.out = b""
        self.dead = False
        self.slot = -1
        self.name = ""

    def send(self, msg):
        if self.dead:
            return
        self.out += (json.dumps(msg, separators=(",", ":")) + "\n").encode()
        self.flush()

    def flush(self):
        while self.out and not self.dead:
            try:
                n = self.s.send(self.out[:65536])
                self.out = self.out[n:]
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                self.dead = True

    def poll(self):
        msgs = []
        if self.dead:
            return msgs
        self.flush()
        while True:
            try:
                data = self.s.recv(65536)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                self.dead = True
                break
            if not data:
                self.dead = True
                break
            self.buf += data
        while b"\n" in self.buf:
            line, self.buf = self.buf.split(b"\n", 1)
            try:
                msgs.append(json.loads(line.decode()))
            except Exception:
                pass
        return msgs

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass
        self.dead = True

def mp_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def mp_name():
    if not mp["name"]:
        mp["name"] = str(commander.get("name") or "Lord") .split(" ")[0][:10] + str(random.randint(10, 99))
    return mp["name"]

def mp_close_net():
    for ln in mp["links"]:
        ln.close()
    mp["links"] = []
    if mp["link"]:
        mp["link"].close()
    mp["link"] = None
    for k in ("lsock", "usock"):
        if mp[k]:
            try:
                mp[k].close()
            except OSError:
                pass
        mp[k] = None

def mp_reset(keep_screen=True):
    global CAPITAL
    if mp["on"]:
        CAPITAL = (4, 2)                       # back to the single-player capital
    mp_close_net()
    mp.update({"on": False, "role": None, "slot": 0, "slots": [], "found": {}, "own": [], "bstr": {},
               "rel": {}, "alive": [], "elapsed": 0.0, "pl": [], "props": [], "trades": [],
               "offers": {}, "over": None, "pvp": None, "spec": None, "bots": {}, "invading": {},
               "dead_me": False, "pend": None, "err": ""})
    mp["diplo"] = {"sel": 1, "trade": False, "give": {}, "want": {}}
    if not keep_screen:
        mp["screen"] = "menu"

# ---------- sending ----------

def mp_is_host():
    return mp["role"] == "host"

def mp_to_host(msg):
    # A client message to the host; on the host itself it is handled directly.
    if mp_is_host():
        host_msg(0, msg)
    elif mp["link"]:
        mp["link"].send(msg)

def mp_to_slot(s, msg):
    if s == 0:
        cli_msg(msg)
        return
    for ln in mp["links"]:
        if ln.slot == s:
            ln.send(msg)
            return

def mp_broadcast(msg, skip=-1):
    for s, sl in enumerate(mp["slots"]):
        if sl["kind"] == "human" and s != skip:
            mp_to_slot(s, msg)

def mp_evt(text, slots=None):
    msg = {"t": "EVT", "x": text}
    if slots is None:
        mp_broadcast(msg)
    else:
        for s in slots:
            if mp["slots"][s]["kind"] == "human":
                mp_to_slot(s, msg)

# ---------- lobby ----------

def mp_new_slots():
    return [{"kind": "human", "name": mp_name()}, {"kind": "open", "name": ""},
            {"kind": "closed", "name": ""}, {"kind": "closed", "name": ""}]

def mp_host_start_lobby():
    mp_reset()
    try:
        ls = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        ls.bind(("", MP_PORT))
        ls.listen(4)
        ls.setblocking(False)
    except OSError as e:
        mp["err"] = "Cannot host: " + str(e)[:60]
        return False
    mp["lsock"] = ls
    try:
        us = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        us.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        us.setblocking(False)
        mp["usock"] = us
    except OSError:
        mp["usock"] = None
    mp["role"] = "host"
    mp["slot"] = 0
    mp["slots"] = mp_new_slots()
    mp["screen"] = "host"
    return True

def mp_join_listen():
    mp_reset()
    mp["screen"] = "join"
    try:
        us = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        us.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        us.bind(("", MP_DISC))
        us.setblocking(False)
        mp["usock"] = us
    except OSError:
        mp["usock"] = None

def mp_connect(ip):
    ip = ip.strip()
    if not ip:
        mp["err"] = "Enter the host's address."
        return False
    try:
        s = socket.create_connection((ip, MP_PORT), timeout=3.0)
    except OSError as e:
        mp["err"] = "Could not connect: " + str(e)[:50]
        return False
    if mp["usock"]:
        try:
            mp["usock"].close()
        except OSError:
            pass
        mp["usock"] = None
    mp["link"] = Link(s)
    mp["role"] = "client"
    mp["screen"] = "wait"
    mp["err"] = ""
    mp["link"].send({"t": "HELLO", "name": mp_name(), "ver": VERSION})
    return True

def mp_lobby_msg():
    return {"t": "LOBBY", "slots": [{"kind": s["kind"], "name": s["name"]} for s in mp["slots"]]}

def mp_lobby_poll(dt):
    # host: accept connections, answer discovery; client: nothing here
    if mp_is_host() and mp["lsock"] and not mp["on"]:
        try:
            while True:
                c, _a = mp["lsock"].accept()
                mp["links"].append(Link(c))
        except (BlockingIOError, InterruptedError):
            pass
        except OSError:
            pass
        mp["disc_t"] -= dt
        if mp["disc_t"] <= 0 and mp["usock"]:
            mp["disc_t"] = 1.0
            n = sum(1 for s in mp["slots"] if s["kind"] in ("human", "bot"))
            pkt = ("KAW|%s|%d|%s" % (mp["slots"][0]["name"], n, VERSION)).encode()
            ip = mp_local_ip()
            for addr in ("255.255.255.255", ip.rsplit(".", 1)[0] + ".255"):
                try:
                    mp["usock"].sendto(pkt, (addr, MP_DISC))
                except OSError:
                    pass
    elif mp["screen"] == "join" and mp["usock"]:
        try:
            while True:
                data, addr = mp["usock"].recvfrom(256)
                p = data.decode(errors="ignore").split("|")
                if len(p) >= 4 and p[0] == "KAW":
                    mp["found"][addr[0]] = (p[1], p[2], p[3], mp_now())
        except (BlockingIOError, InterruptedError):
            pass
        except OSError:
            pass
        for ip in list(mp["found"]):
            if mp_now() - mp["found"][ip][3] > 4.0:
                del mp["found"][ip]

def mp_now():
    return pygame.time.get_ticks() / 1000.0

def mp_host_cycle_slot(i):
    s = mp["slots"][i]
    if s["kind"] == "human":
        return
    nxt = {"open": "bot", "bot": "closed", "closed": "open"}[s["kind"]]
    s["kind"] = nxt
    s["name"] = MP_BOT_NAMES[i % len(MP_BOT_NAMES)] if nxt == "bot" else ""
    mp_broadcast(mp_lobby_msg(), skip=0)

def mp_host_can_start():
    return sum(1 for s in mp["slots"] if s["kind"] in ("human", "bot")) >= 2

def mp_host_start():
    if not mp_host_can_start():
        return
    for s in mp["slots"]:
        if s["kind"] == "open":
            s["kind"], s["name"] = "closed", ""
    seed = random.randint(1, 10 ** 9)
    act = [i for i, s in enumerate(mp["slots"]) if s["kind"] in ("human", "bot")]
    caps = MP_CAPS[len(act)]
    for j, i in enumerate(act):
        mp["slots"][i]["cap"] = list(caps[j])
    for ln in list(mp["links"]):
        if ln.slot < 0:
            ln.send({"t": "FULL"})
            ln.close()
    mp["links"] = [ln for ln in mp["links"] if not ln.dead]
    msg = {"t": "START", "seed": seed,
           "slots": [{"kind": s["kind"], "name": s["name"], "cap": s.get("cap")} for s in mp["slots"]]}
    mp_broadcast(msg)

# ---------- versus map ----------

def make_versus_territories(seed, slots):
    st = random.getstate()
    random.seed(seed)
    caps = [tuple(s["cap"]) for s in slots if s.get("cap")]
    rows = []
    for yy in range(MAP_H):
        row = []
        for xx in range(MAP_W):
            dist = min(abs(xx - cx) + abs(yy - cy) for cx, cy in caps)
            sv = int(clamp_i(9 + dist * 3.4 + random.randint(-3, 5), 9, 45))
            row.append(init_tile({"owner": 0, "name": f"Land {xx+1}-{yy+1}",
                                  "gold": random.randint(10, 35), "food": random.randint(10, 30),
                                  "strength": sv,
                                  "faction": random.choice(["Bandits", "Bandits", "Tribes", "Tribes", "Free Folk"]),
                                  "res": random.choice(["Wood", "Stone", "Iron Ore"])}))
        rows.append(row)
    unique_names(rows, keep=())
    random.setstate(st)
    return rows

def mp_rel_key(a, b):
    return "%d-%d" % (min(a, b), max(a, b))

def mp_rel(a, b):
    if a == b:
        return "SELF"
    return mp["rel"].get(mp_rel_key(a, b), "PEACE")

def mp_pname(s):
    if 0 <= s < len(mp["slots"]):
        return mp["slots"][s]["name"] or ("Player %d" % (s + 1))
    return "?"

def mp_begin(seed, slots, me):
    # Called on every phone when the host starts the match.
    global CAPITAL, selected_tile, state, game_started, year_timer
    global res_panel, terr_panel
    new_game()
    mp["on"] = True
    mp["slots"] = slots
    mp["slot"] = me
    mp["seed"] = seed
    mp["screen"] = "menu"
    territories[:] = make_versus_territories(seed, slots)
    for s, sl in enumerate(slots):
        if sl["kind"] in ("human", "bot"):
            HOUSES[sl["name"]] = MP_COLORS[s]
    for s, sl in enumerate(slots):
        if sl["kind"] not in ("human", "bot"):
            continue
        cx, cy = sl["cap"]
        t = territories[cy][cx]
        t["cap"] = s
        t["strength"] = 30
        t["settle"] = None
        if s == me:
            t["owner"], t["faction"] = 1, "Realm"
            t["name"] = "%s's Capital" % sl["name"][:10]
            t["strength"] = 5
            CAPITAL = (cx, cy)
        else:
            t["owner"], t["faction"], t["house"], t["pl"] = 2, "Kingdom", sl["name"], s
            t["name"] = "%s's Capital" % sl["name"][:10]
    selected_tile = CAPITAL
    for k, v in MP_START.items():
        resources[k] += v
    mp["rel"] = {}
    mp["alive"] = [sl["kind"] in ("human", "bot") for sl in slots]
    mp["props"], mp["trades"], mp["offers"], mp["over"] = [], [], {}, None
    mp["dead_me"], mp["pvp"], mp["spec"], mp["pend"] = False, None, None, None
    mp["elapsed"] = 0.0
    mp["pl"] = [{"army": 0, "tiles": 1 if sl["kind"] in ("human", "bot") else 0, "power": 0} for sl in slots]
    mp["log"] = []
    if mp_is_host():
        mp_host_init_world(slots)
    state = "KINGDOM"
    game_started = True
    notify("The match begins! Take your rivals' capitals.", 4.0)
    mp_note("MATCH START: %d players. Your capital is %s." % (sum(1 for s in slots if s["kind"] in ("human", "bot")), territories[CAPITAL[1]][CAPITAL[0]]["name"]))

def mp_note(text):
    mp["log"].append(text)
    del mp["log"][:-8]
    log_event(text)

# ---------- host: the shared world ----------

def mp_key(x, y):
    return "%d,%d" % (x, y)

def mp_host_init_world(slots):
    mp["own"] = [[-1] * MAP_W for _ in range(MAP_H)]
    mp["bstr"], mp["bots"], mp["invading"], mp["pv"], mp["th"], mp["ph"] = {}, {}, {}, {}, {}, {}
    mp["dirty"] = True
    for s, sl in enumerate(slots):
        if sl["kind"] in ("human", "bot"):
            cx, cy = sl["cap"]
            mp["own"][cy][cx] = s
            if sl["kind"] == "bot":
                mp["bstr"][(cx, cy)] = 24
                mp["bots"][s] = {"tx": random.uniform(6, 10), "war": False}

def mp_alive_slots():
    return [s for s, a in enumerate(mp["alive"]) if a]

def mp_world_msg():
    own = mp["own"]
    tiles = [0] * len(mp["slots"])
    for row in own:
        for o in row:
            if o >= 0:
                tiles[o] += 1
    for s in range(len(mp["pl"])):
        mp["pl"][s]["tiles"] = tiles[s]
    return {"t": "WORLD", "own": own, "bs": {mp_key(x, y): v for (x, y), v in mp["bstr"].items()},
            "alive": mp["alive"], "pl": mp["pl"], "rel": mp["rel"]}

def mp_host_flush_world():
    mp["dirty"] = False
    mp_broadcast(mp_world_msg())

def mp_host_set_owner(x, y, s, why=""):
    # Transfers a land; taking a capital knocks its owner out of the match.
    old = mp["own"][y][x]
    mp["own"][y][x] = s
    mp["dirty"] = True
    if s >= 0 and mp["slots"][s]["kind"] == "bot":
        mp["bstr"].setdefault((x, y), 18)
    elif (x, y) in mp["bstr"] and (s < 0 or mp["slots"][s]["kind"] != "bot"):
        del mp["bstr"][(x, y)]
    cap = territories[y][x].get("cap")
    if cap is not None and cap != s and mp["alive"][cap]:
        mp_host_eliminate(cap, s)

def mp_host_eliminate(c, by):
    mp["alive"][c] = False
    for yy in range(MAP_H):
        for xx in range(MAP_W):
            if mp["own"][yy][xx] == c:
                mp["own"][yy][xx] = -1
                mp["bstr"].pop((xx, yy), None)
    mp["bots"].pop(c, None)
    mp["dirty"] = True
    for k in list(mp["rel"]):
        a, b_ = k.split("-")
        if int(a) == c or int(b_) == c:
            del mp["rel"][k]
    txt = "%s's capital fell%s: %s is out of the game." % (
        mp_pname(c), (" to " + mp_pname(by)) if by >= 0 else "", mp_pname(c))
    mp_evt(txt)
    if mp["slots"][c]["kind"] == "human":
        mp_to_slot(c, {"t": "ELIM", "by": by})
    mp_host_check_over()

def mp_host_check_over():
    if mp["over"]:
        return
    alive = mp_alive_slots()
    allied = len(alive) >= 2 and all(mp_rel(a, b_) == "ALLY" for a in alive for b_ in alive if a < b_)
    if len(alive) <= 1 or allied:
        mp["over"] = {"win": alive, "allied": allied}
        mp_broadcast({"t": "OVER", "win": alive, "allied": allied})
        mp_host_flush_world()

def mp_host_set_rel(a, b_, val, text=None):
    if val == "PEACE":
        mp["rel"].pop(mp_rel_key(a, b_), None)
    else:
        mp["rel"][mp_rel_key(a, b_)] = val
    mp["dirty"] = True
    if text:
        mp_evt(text)
    mp_host_check_over()

def mp_host_diplo(frm, act, to):
    if not (0 <= to < len(mp["slots"])) or to == frm or not mp["alive"][to] or not mp["alive"][frm]:
        return
    cur = mp_rel(frm, to)
    fn, tn = mp_pname(frm), mp_pname(to)
    if act == "WAR":
        if cur == "ALLY":
            mp_evt("Break the alliance with %s before declaring war." % tn, [frm])
        elif cur != "WAR":
            mp_host_set_rel(frm, to, "WAR", "%s declares WAR on %s!" % (fn, tn))
    elif act == "BREAK":
        if cur == "ALLY":
            mp_host_set_rel(frm, to, "PEACE", "%s ends the alliance with %s." % (fn, tn))
    elif act in ("ALLY", "PEACE"):
        if (act == "ALLY" and cur == "ALLY") or (act == "PEACE" and cur != "WAR"):
            return
        if act == "ALLY" and cur == "WAR":
            mp_evt("End the war with %s first (propose peace)." % tn, [frm])
            return
        if mp["slots"][to]["kind"] == "bot":
            ok = random.random() < (0.55 if mp["elapsed"] < MP_BOT_WAR + 60 else 0.2)
            if act == "ALLY" and mp["elapsed"] > MP_BOT_WAR + 120:
                ok = False
            mp_host_set_rel(frm, to, "ALLY" if act == "ALLY" else "PEACE",
                            ("%s and %s are now ALLIES." % (fn, tn)) if act == "ALLY" else ("%s and %s make PEACE." % (fn, tn))) if ok else \
                mp_evt("%s refuses your offer." % tn, [frm])
            return
        pid = mp["next_id"]
        mp["next_id"] += 1
        mp["ph"][pid] = (frm, to, act)
        mp_to_slot(to, {"t": "PROP", "id": pid, "from": frm, "act": act})
        mp_evt("Offer sent to %s." % tn, [frm])

def mp_host_prop_reply(frm, pid, ok):
    p = mp["ph"].pop(pid, None)
    if not p or p[1] != frm:
        return
    a, b_, act = p
    if ok:
        if act == "ALLY":
            mp_host_set_rel(a, b_, "ALLY", "%s and %s are now ALLIES." % (mp_pname(a), mp_pname(b_)))
        else:
            mp_host_set_rel(a, b_, "PEACE", "%s and %s make PEACE." % (mp_pname(a), mp_pname(b_)))
    else:
        mp_evt("%s declined your offer." % mp_pname(b_), [a])

# ---------- host: messages from players ----------

def host_msg(s, m):
    t = m.get("t")
    if t == "STATE":
        mp["pl"][s]["army"] = int(m.get("army", 0))
        mp["pl"][s]["power"] = int(m.get("power", 0))
    elif t == "CAPTURE":
        x, y = int(m["x"]), int(m["y"])
        o = mp["own"][y][x]
        if o == s:
            return
        if o == -1 or mp["slots"][o]["kind"] == "bot":
            mp_host_set_owner(x, y, s)
        else:
            mp_to_slot(s, {"t": "LOSE", "x": x, "y": y, "to": o})       # a rival human got there first
    elif t == "DIPLO":
        mp_host_diplo(s, m.get("act"), int(m.get("to", -1)))
    elif t == "PROP_REPLY":
        mp_host_prop_reply(s, int(m["id"]), bool(m.get("ok")))
    elif t == "TRADE_OFFER":
        to = int(m.get("to", -1))
        if not (0 <= to < len(mp["slots"])) or mp["slots"][to]["kind"] != "human" or not mp["alive"][to] \
                or mp_rel(s, to) == "WAR":
            mp_to_slot(s, {"t": "TRADE_NO", "id": m["id"], "why": "They cannot trade with you now."})
            return
        mp["th"][m["id"]] = (s, to)
        mp_to_slot(to, {"t": "TRADE", "id": m["id"], "from": s, "give": m["give"], "want": m["want"]})
    elif t in ("TRADE_ACCEPT", "TRADE_DECLINE"):
        tr = mp["th"].pop(m.get("id"), None)
        if tr and tr[1] == s:
            if t == "TRADE_ACCEPT":
                mp_to_slot(tr[0], {"t": "TRADE_DONE", "id": m["id"], "want": m.get("want", {})})
            else:
                mp_to_slot(tr[0], {"t": "TRADE_NO", "id": m["id"], "why": mp_pname(s) + " declined the trade."})
    elif t == "LOST":
        x, y, to = int(m["x"]), int(m["y"]), int(m.get("to", -1))
        mp["invading"].pop((x, y), None)
        if mp["own"][y][x] == s and 0 <= to < len(mp["slots"]) and mp["alive"][to]:
            mp_host_set_owner(x, y, to)
            mp_evt("%s took %s from %s." % (mp_pname(to), territories[y][x]["name"], mp_pname(s)))
    elif t == "HELD":
        x, y = int(m["x"]), int(m["y"])
        src = mp["invading"].pop((x, y), None)
        if src and mp["own"][src[1]][src[0]] in mp["bots"]:
            mp["bots"][mp["own"][src[1]][src[0]]]["tx"] += 25.0
        if src and src in mp["bstr"]:
            mp["bstr"][src] = max(8, mp["bstr"][src] - 4)
            mp["dirty"] = True
    elif t == "PVP_REQ":
        mp_host_pvp_req(s, int(m["x"]), int(m["y"]))
    elif t == "PVP_DEF":
        pv = mp["pv"].get(m["id"])
        if pv and pv["def"] == s and pv["st"] == "ask":
            pv["st"] = "go"
            mp_to_slot(pv["att"], {"t": "PVP_GO", "id": m["id"], "entries": m.get("entries"),
                                   "seed": pv["seed"], "x": pv["x"], "y": pv["y"], "dname": mp_pname(s)})
    elif t == "PVP_BEGIN":
        pv = mp["pv"].get(m["id"])
        if pv and pv["att"] == s:
            pv["st"] = "fight"
            mp_to_slot(pv["def"], {"t": "PVP_WATCH", "id": m["id"], "att": m["att"], "seed": pv["seed"],
                                   "x": pv["x"], "y": pv["y"], "aname": mp_pname(s)})
    elif t == "SNAP":
        pv = mp["pv"].get(m["id"])
        if pv and pv["att"] == s:
            mp_to_slot(pv["def"], m)
    elif t == "PVP_END":
        mp_host_pvp_end(s, m)
    elif t == "PVP_ABORT":
        pv = mp["pv"].pop(m.get("id"), None)
        if pv:
            other = pv["def"] if s == pv["att"] else pv["att"]
            mp_to_slot(other, {"t": "PVP_VOID", "id": m["id"]})
    elif t == "LEAVE":
        mp_host_player_left(s)

def mp_host_pvp_req(att, x, y):
    d = mp["own"][y][x]
    why = None
    if d < 0 or d == att or not mp["alive"][d]:
        why = "That land is not held by a rival."
    elif mp_rel(att, d) != "WAR":
        why = "You are not at war with %s." % mp_pname(d)
    elif any(p["x"] == x and p["y"] == y for p in mp["pv"].values()):
        why = "That land is already under attack."
    if why:
        mp_to_slot(att, {"t": "PVP_NO", "why": why})
        return
    pid = mp["next_id"]
    mp["next_id"] += 1
    seed = random.randint(1, 10 ** 9)
    mp["pv"][pid] = {"att": att, "def": d, "x": x, "y": y, "seed": seed, "st": "ask", "t0": mp["elapsed"]}
    mp_to_slot(d, {"t": "PVP_DEF_REQ", "id": pid, "x": x, "y": y, "from": att})
    mp_evt("%s is attacking %s's land %s!" % (mp_pname(att), mp_pname(d), territories[y][x]["name"]), [d])

def mp_host_pvp_end(s, m):
    pv = mp["pv"].pop(m.get("id"), None)
    if not pv or pv["att"] != s:
        return
    x, y, d = pv["x"], pv["y"], pv["def"]
    won = bool(m.get("victory"))
    if won and mp["own"][y][x] == d:
        mp_host_set_owner(x, y, s)
        mp_evt("%s conquered %s from %s!" % (mp_pname(s), territories[y][x]["name"], mp_pname(d)))
    elif not won:
        mp_evt("%s drove %s's army back from %s." % (mp_pname(d), mp_pname(s), territories[y][x]["name"]))
    mp_to_slot(d, {"t": "PVP_RESULT", "id": m["id"], "victory": won, "foe": m.get("foe"),
                   "x": x, "y": y, "by": s})

def mp_host_player_left(s):
    if not mp["on"]:
        sl = mp["slots"][s]
        sl["kind"], sl["name"] = "open", ""
        mp_broadcast(mp_lobby_msg(), skip=0)
        return
    sl = mp["slots"][s]
    if sl["kind"] != "human":
        return
    sl["kind"] = "bot"
    sl["name"] = sl["name"] + " (bot)"
    HOUSES[sl["name"]] = MP_COLORS[s]
    for yy in range(MAP_H):
        for xx in range(MAP_W):
            if mp["own"][yy][xx] == s:
                mp["bstr"][(xx, yy)] = 18
    mp["bots"][s] = {"tx": random.uniform(6, 10), "war": False}
    for pid, pv in list(mp["pv"].items()):
        if s in (pv["att"], pv["def"]):
            mp["pv"].pop(pid)
            other = pv["def"] if s == pv["att"] else pv["att"]
            mp_to_slot(other, {"t": "PVP_VOID", "id": pid})
    for tid, tr in list(mp["th"].items()):
        if s in tr:
            mp["th"].pop(tid)
            if tr[0] != s:
                mp_to_slot(tr[0], {"t": "TRADE_NO", "id": tid, "why": "The player left."})
    mp_evt("%s left the match; a bot rules their kingdom now." % sl["name"])
    mp_broadcast({"t": "SLOTS", "slots": [{"kind": q["kind"], "name": q["name"], "cap": q.get("cap")} for q in mp["slots"]]})
    mp["dirty"] = True

# ---------- host: bots ----------

def mp_bot_tiles(s):
    return [(x, y) for y in range(MAP_H) for x in range(MAP_W) if mp["own"][y][x] == s]

def mp_host_bots(dt):
    el = mp["elapsed"]
    for s, bs in list(mp["bots"].items()):
        if not mp["alive"][s]:
            continue
        if el > MP_BOT_WAR and not bs["war"]:
            bs["war"] = True
            for o in mp_alive_slots():
                if o != s and mp_rel(s, o) == "PEACE":
                    mp_host_set_rel(s, o, "WAR", "%s declares WAR on %s!" % (mp_pname(s), mp_pname(o)))
        bs["tx"] -= dt
        if bs["tx"] > 0:
            continue
        bs["tx"] = random.uniform(16, 26)
        tiles = mp_bot_tiles(s)
        for p in tiles:
            mp["bstr"][p] = min(60 if territories[p[1]][p[0]].get("cap") == s else 46, mp["bstr"].get(p, 14) + 1)
        mp["dirty"] = True
        opts = []
        for (x, y) in tiles:
            for nx, ny in neighbours4(x, y):
                o = mp["own"][ny][nx]
                if o == -1:
                    if len(tiles) < 3 + int(el / 75.0):          # bots grow with time, not all at once
                        opts.append((1.6 if len(tiles) < 4 else 0.8, "take", (x, y), (nx, ny)))
                elif o != s and mp_rel(s, o) == "WAR":
                    if territories[ny][nx].get("cap") is not None and el < MP_BOT_WAR + 150:
                        continue                                  # capitals are left alone early on
                    if mp["slots"][o]["kind"] == "human" and el < bs.get("hit_ok", 0):
                        continue                                  # one march on a human at a time, with a pause
                    opts.append((1.0 + (0.5 if mp["slots"][o]["kind"] == "human" else 0.0), "atk", (x, y), (nx, ny)))
        if not opts:
            continue
        pick = random.random() * sum(o[0] for o in opts)
        for w, kind, src, dst in opts:
            pick -= w
            if pick <= 0:
                break
        ss = mp["bstr"].get(src, 14)
        o = mp["own"][dst[1]][dst[0]]
        if kind == "take":
            ts = territories[dst[1]][dst[0]]["strength"]
            if random.random() < ss / (ss + ts * 1.15):
                mp_host_set_owner(dst[0], dst[1], s)
                mp["bstr"][dst] = int(clamp((ss + ts) / 2 + 2, 10, 46))
                mp["bstr"][src] = max(8, ss - 3)
            else:
                mp["bstr"][src] = max(8, ss - 2)
        elif mp["slots"][o]["kind"] == "bot":
            ts = mp["bstr"].get(dst, 14)
            if random.random() < ss / (ss + ts * 1.15):
                mp_host_set_owner(dst[0], dst[1], s)
                mp["bstr"][dst] = int(clamp((ss + ts) / 2 + 2, 10, 46))
                mp["bstr"][src] = max(8, ss - 3)
                mp_evt("%s seized %s from %s." % (mp_pname(s), territories[dst[1]][dst[0]]["name"], mp_pname(o)))
            else:
                mp["bstr"][src] = max(8, ss - 2)
                mp["bstr"][dst] = max(8, ts - 1)
        elif dst not in mp["invading"] and not any(p["x"] == dst[0] and p["y"] == dst[1] for p in mp["pv"].values()):
            mp["invading"][dst] = src
            bs["hit_ok"] = el + 75.0
            mp_to_slot(o, {"t": "BOT_INVADE", "x": dst[0], "y": dst[1], "by": s,
                           "str": int(clamp(ss * 0.9, 10, 48)), "house": mp_pname(s)})

# ---------- host frame ----------

def mp_host_poll(dt):
    for ln in mp["links"]:
        for m in ln.poll():
            if ln.slot < 0:
                if m.get("t") == "HELLO":
                    if mp["on"] or m.get("ver") != VERSION:
                        ln.send({"t": "FULL" if mp["on"] else "BADVER", "ver": VERSION})
                        ln.close()
                        continue
                    free = [i for i, s in enumerate(mp["slots"]) if s["kind"] == "open"]
                    if not free:
                        ln.send({"t": "FULL"})
                        ln.close()
                        continue
                    i = free[0]
                    ln.slot, ln.name = i, str(m.get("name", "Player"))[:12]
                    mp["slots"][i] = {"kind": "human", "name": ln.name}
                    ln.send({"t": "WELCOME", "slot": i})
                    mp_broadcast(mp_lobby_msg(), skip=0)
            else:
                host_msg(ln.slot, m)
    for ln in list(mp["links"]):
        if ln.dead:
            mp["links"].remove(ln)
            if ln.slot >= 0:
                mp_host_player_left(ln.slot)
    if not mp["on"]:
        return
    mp["elapsed"] += dt
    mp_host_bots(dt)
    mp["world_t"] -= dt
    if mp["dirty"] and mp["world_t"] <= 0 or mp["world_t"] <= -3.0:
        mp["world_t"] = 0.3
        mp_host_flush_world()
    for pid, pv in list(mp["pv"].items()):
        if pv["st"] == "ask" and mp["elapsed"] - pv["t0"] > 8.0:
            pv["st"] = "go"                                    # the defender did not answer: a garrison stands in
            mp_to_slot(pv["att"], {"t": "PVP_GO", "id": pid, "entries": None, "seed": pv["seed"],
                                   "x": pv["x"], "y": pv["y"], "dname": mp_pname(pv["def"])})

# ---------- player side: handling what the host says ----------

def cli_msg(m):
    t = m.get("t")
    if t == "WELCOME":
        mp["slot"] = int(m["slot"])
    elif t == "LOBBY":
        mp["slots"] = m["slots"]
    elif t == "START":
        mp_begin(int(m["seed"]), m["slots"], mp["slot"])
    elif t == "SLOTS":
        mp["slots"] = m["slots"]
        for s, sl in enumerate(mp["slots"]):
            if sl["kind"] in ("human", "bot"):
                HOUSES[sl["name"]] = MP_COLORS[s]
    elif t == "FULL":
        mp_reset()
        mp["err"] = "The match is full or already started."
        mp["screen"] = "join"
    elif t == "BADVER":
        mp_reset()
        mp["err"] = "The host runs version %s." % m.get("ver")
        mp["screen"] = "join"
    elif not mp["on"]:
        return
    elif t == "WORLD":
        mp_apply_world(m)
    elif t == "EVT":
        mp_note(m["x"])
        notify(m["x"], 4.0)
    elif t == "PROP":
        mp["props"].append({"id": m["id"], "from": int(m["from"]), "act": m["act"], "t": mp_now()})
    elif t == "TRADE":
        mp["trades"].append({"id": m["id"], "from": int(m["from"]), "give": m["give"],
                             "want": m["want"], "t": mp_now()})
    elif t == "TRADE_DONE":
        off = mp["offers"].pop(m["id"], None)
        if off:
            for k, v in m.get("want", {}).items():
                if k in resources:
                    resources[k] += int(v)
            notify("Trade complete: %s sent %s." % (mp_pname(off["to"]), cost_text(m.get("want", {})) or "nothing"), 4.0)
    elif t == "TRADE_NO":
        off = mp["offers"].pop(m["id"], None)
        if off:
            for k, v in off["give"].items():
                resources[k] += int(v)
            notify(m.get("why", "Trade refused.") + " Your goods are returned.", 4.0)
        elif m.get("why"):
            notify(m["why"], 3.0)
    elif t == "BOT_INVADE":
        mp_bot_invade(m)
    elif t == "LOSE":
        mp_lose_tile(int(m["x"]), int(m["y"]), int(m["to"]))
    elif t == "ELIM":
        mp_defeat(int(m.get("by", -1)))
    elif t == "OVER":
        mp["over"] = {"win": m["win"], "allied": m.get("allied")}
        set_state("MPEND")
    elif t == "PVP_NO":
        mp["pend"] = None
        notify(m.get("why", "The attack was refused."), 4.0)
    elif t == "PVP_DEF_REQ":
        mp_pvp_defend_request(m)
    elif t == "PVP_GO":
        mp_pvp_go(m)
    elif t == "PVP_WATCH":
        mp_spectate_begin(m)
    elif t == "SNAP":
        mp_spectate_snap(m)
    elif t == "PVP_RESULT":
        mp_pvp_result(m)
    elif t == "PVP_VOID":
        mp_spectate_end("The battle was called off.")

def set_state(s):
    global state
    state = s

def mp_apply_world(m):
    me = mp["slot"]
    mp["alive"] = m["alive"]
    mp["pl"] = m["pl"]
    mp["rel"] = m["rel"]
    bs = m.get("bs", {})
    for y in range(MAP_H):
        for x in range(MAP_W):
            o = m["own"][y][x]
            t = territories[y][x]
            if t["owner"] == 1 or o == me:
                continue                              # a land I hold is mine until told otherwise
            if o == -1:
                if t["owner"] == 2:
                    t.update({"owner": 0, "faction": "Free Folk", "house": "", "strength": 16})
                    t.pop("pl", None)
                continue
            t["owner"], t["faction"], t["house"], t["pl"] = 2, "Kingdom", mp_pname(o), o
            k = mp_key(x, y)
            if k in bs:
                t["strength"] = int(bs[k])
            elif mp["slots"][o]["kind"] == "human":
                t["strength"] = int(clamp(10 + mp["pl"][o].get("army", 0) / 4.0, 10, 48))

def mp_tile_xy(t):
    for y in range(MAP_H):
        for x in range(MAP_W):
            if territories[y][x] is t:
                return x, y
    return None

def mp_lose_tile(x, y, to):
    t = territories[y][x]
    t.update({"owner": 2, "faction": "Kingdom", "house": mp_pname(to), "pl": to, "raid": 0.0,
              "invade": False, "strength": 16, "stock": {k: 0.0 for k in RES_KEYS}})
    clear_tile_ownership(t)
    for cv in convoys[:]:
        if [p for p in cv["path"] if territories[p[1]][p[0]] is t]:
            end_convoy(cv)
    mp_note("%s has fallen to %s!" % (t["name"], mp_pname(to)))
    notify("%s fell to %s!" % (t["name"], mp_pname(to)), 5.0)

def mp_defeat(by):
    mp["dead_me"] = True
    set_state("MPEND")
    mp_note("Your capital has fallen.")

def mp_bot_invade(m):
    x, y = int(m["x"]), int(m["y"])
    t = territories[y][x]
    # An attacker must really border the land it marches on (this also keeps a surrounded capital safe).
    border = any(territories[ny][nx]["owner"] == 2 and territories[ny][nx].get("pl") == int(m["by"])
                 for nx, ny in neighbours4(x, y))
    if t["owner"] != 1 or t.get("raid", 0) > 0 or mp["dead_me"] or not border:
        mp_to_host({"t": "HELD", "x": x, "y": y})
        return
    t["raid"] = 45.0
    t["invade"] = True
    t["raid_faction"] = "Kingdom"
    t["raid_strength"] = int(m["str"])
    t["raid_house"] = m["house"]
    t["mp_by"] = int(m["by"])
    mp_note("%s marches on %s! Defend it within 45s." % (m["house"], t["name"]))
    notify("%s marches on %s!" % (m["house"], t["name"]), 5.0)
    try:
        guards_react_invasion(t, x, y)
    except Exception:
        pass
    if "ping_add" in globals():
        pass

def mp_invasion_resolved(t, lost):
    # Called when a bot invasion of one of my lands ends (garrison held, or the land fell).
    xy = mp_tile_xy(t)
    if not xy or not mp["on"]:
        return
    by = t.get("mp_by")
    if lost and by is not None:
        mp_to_host({"t": "LOST", "x": xy[0], "y": xy[1], "to": by})
        t["pl"] = by
        t["house"] = mp_pname(by)
    else:
        mp_to_host({"t": "HELD", "x": xy[0], "y": xy[1]})
    t.pop("mp_by", None)

def mp_captured(tile, pvp=False):
    # I took a land in battle.
    if not mp["on"]:
        return
    xy = mp_tile_xy(tile)
    if xy:
        tile.pop("pl", None)
        tile["house"] = ""
        if not pvp:
            mp_to_host({"t": "CAPTURE", "x": xy[0], "y": xy[1]})

# ---------- player side: periodic ----------

def mp_client_tick(dt):
    mp["state_t"] -= dt
    if mp["state_t"] <= 0:
        mp["state_t"] = 2.0
        mp_to_host({"t": "STATE", "army": army_total(), "power": army_total() + sum(1 for r in territories for q in r if q["owner"] == 1) * 5})
    now = mp_now()
    for tr in mp["trades"][:]:
        if now - tr["t"] > 60:
            mp["trades"].remove(tr)
            mp_to_host({"t": "TRADE_DECLINE", "id": tr["id"]})
    for pr in mp["props"][:]:
        if now - pr["t"] > 60:
            mp["props"].remove(pr)
            mp_to_host({"t": "PROP_REPLY", "id": pr["id"], "ok": False})
    sp = mp["spec"]
    if sp and now - sp["last"] > 25.0:
        mp_spectate_end("The attacker's connection was lost.")
    if mp["pend"] and now - mp["pend"]["t"] > 20.0:
        mp["pend"] = None
        notify("The attack could not be started.", 3.0)

def mp_host_gone():
    on = mp["on"]
    mp_reset()
    global state, game_started
    mp["err"] = "The host left. The match is over."
    mp["screen"] = "menu"
    state = "MENU"
    game_started = False if on else game_started

def mp_poll(dt):
    if mp["role"] is None:
        return
    if mp_is_host():
        mp_lobby_poll(dt)
        mp_host_poll(dt)
    else:
        mp_lobby_poll(dt)
        ln = mp["link"]
        if ln:
            for m in ln.poll():
                cli_msg(m)
            if ln.dead and mp["role"] == "client":
                mp_host_gone()
                return
    if mp["on"]:
        mp_client_tick(dt)
        mp_spec_update(dt)

def mp_leave():
    global state, game_started
    if mp["role"] == "client" and mp["link"]:
        mp["link"].send({"t": "LEAVE"})
        mp["link"].flush()
    was = mp["on"]
    mp_reset()
    mp["screen"] = "menu"
    state = "MENU"
    if was:
        game_started = False

# ---------- trade / diplomacy actions ----------

def mp_send_trade(to):
    d = mp["diplo"]
    give = {k: v for k, v in d["give"].items() if v > 0}
    want = {k: v for k, v in d["want"].items() if v > 0}
    if not give and not want:
        notify("Set what you give and what you want.")
        return
    if mp_rel(mp["slot"], to) == "WAR":
        notify("You cannot trade with someone you are at war with.")
        return
    if not can_pay(give):
        notify("You do not have those goods.")
        return
    pay(give)
    tid = "%d-%d" % (mp["slot"], mp["next_id"])
    mp["next_id"] += 1
    mp["offers"][tid] = {"to": to, "give": give, "want": want}
    mp_to_host({"t": "TRADE_OFFER", "id": tid, "to": to, "give": give, "want": want})
    d["give"], d["want"], d["trade"] = {}, {}, False
    notify("Trade offer sent to %s." % mp_pname(to))

def mp_trade_answer(tr, ok):
    mp["trades"].remove(tr)
    if ok:
        want = {k: int(v) for k, v in tr["want"].items()}
        if not can_pay(want):
            mp["trades"].append(tr)
            notify("You cannot afford that: " + missing_text(want))
            return
        pay(want)
        for k, v in tr["give"].items():
            resources[k] += int(v)
        mp_to_host({"t": "TRADE_ACCEPT", "id": tr["id"], "want": want})
        notify("Trade accepted.")
    else:
        mp_to_host({"t": "TRADE_DECLINE", "id": tr["id"]})

def mp_prop_answer(pr, ok):
    mp["props"].remove(pr)
    mp_to_host({"t": "PROP_REPLY", "id": pr["id"], "ok": ok})

# ---------- player vs player battles ----------

def mp_conquest_gate(x, y):
    # Returns True when start_conquest must stop here (refused, or a duel was requested).
    tile = territories[y][x]
    if mp["dead_me"] or mp["over"]:
        notify("The match is over for you.")
        return True
    if tile["owner"] != 2 or tile.get("pl") is None:
        return False
    s = tile["pl"]
    if mp_rel(mp["slot"], s) != "WAR":
        notify("Declare war on %s first (MP tab)." % mp_pname(s))
        return True
    if mp["slots"][s]["kind"] != "human":
        return False                                # bots fight like ordinary enemy lands
    if mp["pend"] or battle_in_progress():
        notify("Finish your current battle first.")
        return True
    if reserve_count() < 3 or resources["Food"] < 20:
        notify("Need at least 3 soldiers and 20 food.")
        return True
    mp["pend"] = {"x": x, "y": y, "t": mp_now()}
    mp_to_host({"t": "PVP_REQ", "x": x, "y": y})
    notify("Sending your army against %s..." % mp_pname(s))
    return True

def mp_clean_json(o):
    return json.loads(json.dumps(o, default=list))

def mp_build_defenders():
    ents = [dict(e) for e in player_roster_entries(1, 100)]
    n_garr = 5 + (4 if CAPITAL and mp.get("def_cap") else 0)
    for _ in range(n_garr):
        lk = make_look()
        ents.append({"kind": "Infantry", "rank": 0, "weight": 1, "kit": None, "sids": [],
                     "name": gen_name(lk["sex"]), "look": lk, "tint": duty_tint("reserve"),
                     "inj": 0.0, "skill": 1, "disc": 1})
    ents.sort(key=lambda r: -r["rank"])
    assign_kits(ents)
    return mp_clean_json(ents)

def mp_pvp_defend_request(m):
    x, y = int(m["x"]), int(m["y"])
    mp["def_cap"] = (x, y) == CAPITAL
    if territories[y][x]["owner"] != 1 or mp["dead_me"]:
        mp_to_host({"t": "PVP_DEF", "id": m["id"], "entries": None})
        return
    ents = mp_build_defenders()
    mp.setdefault("pvp_def", {})[m["id"]] = ents
    mp_to_host({"t": "PVP_DEF", "id": m["id"], "entries": ents})
    notify("%s attacks %s!" % (mp_pname(int(m["from"])), territories[y][x]["name"]), 5.0)

PVP_OV = None

def mp_pvp_go(m):
    global PVP_OV
    pend = mp["pend"]
    mp["pend"] = None
    if not pend:
        mp_to_host({"t": "PVP_ABORT", "id": m["id"]})
        return
    x, y = pend["x"], pend["y"]
    if resources["Food"] < 20 or reserve_count() < 3:
        mp_to_host({"t": "PVP_ABORT", "id": m["id"]})
        notify("Not enough food or soldiers.")
        return
    resources["Food"] -= 20
    PVP_OV = {"foe": m.get("entries"), "spec": False}
    random.seed(int(m["seed"]))
    try:
        start_battle(x, y)
    finally:
        PVP_OV = None
        random.seed()
    b = battle
    if b is None or b.get("target") != (x, y):
        mp_to_host({"t": "PVP_ABORT", "id": m["id"]})
        return
    b["pvp"] = {"id": m["id"], "x": x, "y": y, "snap": 0.0}
    mp["pvp"] = b["pvp"]
    mp_to_host({"t": "PVP_BEGIN", "id": m["id"], "att": mp_clean_json(b.get("pvp_pl") or [])})

def mp_battle_tick(b, dt):
    # While I attack another player, stream the fight to them four times a second.
    pv = b.get("pvp")
    if not pv or b["over"]:
        return
    pv["snap"] -= dt
    if pv["snap"] > 0:
        return
    pv["snap"] = 0.25
    us = []
    dead = []
    for u in b["units"]:
        if u.alive:
            us.append([u.uid, round(u.x, 1), round(u.y, 1), int(u.hp), u.face, u.state, round(u.swing, 2)])
        elif u.dead:
            dead.append(u.uid)
    mp_to_host({"t": "SNAP", "id": pv["id"], "tt": round(b["t"], 1), "u": us, "d": dead})

def mp_pvp_finish(b, victory):
    pv = b.get("pvp")
    if not pv:
        return
    dead, inj = [], {}
    for u in b["units"]:
        if u.side != "enemy" or u.support:
            continue
        for sid in u.sids:
            if u.dead:
                dead.append(sid)
            else:
                loss = 1.0 - clamp(u.hp / max(1.0, u.maxhp), 0.0, 1.0)
                if loss > 0.02:
                    inj[str(sid)] = round(loss * 75.0, 1)
    mp_to_host({"t": "PVP_END", "id": pv["id"], "victory": bool(victory), "foe": {"dead": dead, "inj": inj}})
    mp["pvp"] = None

def mp_pvp_result(m):
    # The fight for my land is over: apply my losses and the result.
    foe = m.get("foe") or {}
    global ROSTER_READY
    ROSTER_READY = False
    dead = set(foe.get("dead", []))
    gone = []
    for s in roster:
        if s["id"] in dead:
            if random.random() < 0.2:
                s["inj"] = min(100.0, 80.0 + random.random() * 15)
            else:
                gone.append(s)
        elif str(s["id"]) in foe.get("inj", {}):
            s["inj"] = min(100.0, s["inj"] + float(foe["inj"][str(s["id"])]))
    ids = set(s["id"] for s in gone)
    cnt = {}
    for s in gone:
        cnt[(s["kind"], s["rank"])] = cnt.get((s["kind"], s["rank"]), 0) + 1
    roster[:] = [s for s in roster if s["id"] not in ids]
    for (k, r), n in cnt.items():
        remove_soldiers(k, r, n)
    ROSTER_READY = True
    sync_army()
    x, y = int(m["x"]), int(m["y"])
    if m.get("victory"):
        mp_lose_tile(x, y, int(m["by"]))
        mp_spectate_end("%s has fallen to %s." % (territories[y][x]["name"], mp_pname(int(m["by"]))))
    else:
        mp_note("Your army held %s against %s." % (territories[y][x]["name"], mp_pname(int(m["by"]))))
        mp_spectate_end("%s held against %s!" % (territories[y][x]["name"], mp_pname(int(m["by"]))))

# ---------- watching a fight for my land ----------

def mp_spectate_begin(m):
    global PVP_OV
    mine = (mp.get("pvp_def") or {}).pop(m["id"], None)
    x, y = int(m["x"]), int(m["y"])
    PVP_OV = {"player": m["att"], "foe": mine, "spec": True}
    cap = settings.get("field_cap", 0)
    settings["field_cap"] = 0
    random.seed(int(m["seed"]))
    try:
        b = start_battle(x, y, False, None, True)
    finally:
        PVP_OV = None
        settings["field_cap"] = cap
        random.seed()
    if not b:
        return
    b["spec"] = True
    b["pvp"] = {"id": m["id"]}
    b["name"] = territories[y][x]["name"]
    for u in b["units"]:
        u.nx, u.ny = u.x, u.y
    mp["spec"] = {"b": b, "last": mp_now(), "id": m["id"], "aname": m.get("aname", "?"), "x": x, "y": y}
    mp_note("%s attacks %s! Watch the battle live." % (m.get("aname", "?"), b["name"]))
    notify("Battle for %s: watch it live!" % b["name"], 5.0)
    set_state("SPEC")

def mp_spectate_snap(m):
    sp = mp["spec"]
    if not sp or sp["id"] != m["id"]:
        return
    b = sp["b"]
    sp["last"] = mp_now()
    b["t"] = m.get("tt", b["t"])
    us = b["units"]
    seen = set()
    for rec in m["u"]:
        i = rec[0]
        if i >= len(us):
            continue
        u = us[i]
        seen.add(i)
        u.alive, u.dead = True, False
        u.nx, u.ny = rec[1], rec[2]
        u.hp = rec[3]
        u.face = rec[4]
        u.state = rec[5]
        if rec[6] > u.swing:
            u.swing = rec[6]
    for i in m.get("d", []):
        if i < len(us) and us[i].alive:
            u = us[i]
            u.alive, u.dead, u.hp = False, True, 0.0
            u.x, u.y = u.nx, u.ny
            b["marks"]["blood"].append([u.x, u.y, 6, b["t"]])
    for i, u in enumerate(us):
        if u.alive and i not in seen and b["t"] > 2:
            u.alive = False                                      # held back in reserve

def mp_spec_update(dt):
    sp = mp["spec"]
    if not sp:
        return
    k = min(1.0, dt * 9.0)
    for u in sp["b"]["units"]:
        if u.alive:
            nx = getattr(u, "nx", u.x)
            ny = getattr(u, "ny", u.y)
            u.moving = abs(nx - u.x) + abs(ny - u.y) > 1.0
            u.x += (nx - u.x) * k
            u.y += (ny - u.y) * k
            u.swing = max(0.0, u.swing - dt * 3.0)
            u.hurt = max(0.0, u.hurt - dt)

def mp_spectate_end(text):
    global state
    if mp["spec"]:
        mp["spec"] = None
        if state == "SPEC":
            state = "KINGDOM"
    if text:
        notify(text, 5.0)

# ==================== screens ====================

def mp_slot_label(i, sl):
    k = sl["kind"]
    if k == "human":
        return (sl["name"] or "Player") + (" (HOST)" if i == 0 else "")
    if k == "bot":
        return sl["name"] + " (BOT)"
    return "OPEN - waiting for a player" if k == "open" else "closed"

def draw_mp_lobby():
    canvas.fill((35, 43, 34))
    draw_text("MULTIPLAYER", 360, 22, COLORS["gold"], TITLE)
    sc = mp["screen"]
    if sc == "menu":
        draw_text("Play on the same Wi-Fi or hotspot. Everyone needs the same game version.", 200, 96, COLORS["white"], SMALL)
        draw_text("2 to 4 kingdoms start at opposite sides of the map. Lose your capital and you are out.", 160, 122, COLORS["grey"], SMALL)
        button("MPL_HOST", "HOST A GAME", 350, 190, 260, 52, COLORS["green"], FONT)
        button("MPL_JOIN", "JOIN A GAME", 350, 256, 260, 52, COLORS["blue"], FONT)
        button("MPL_BACK", "BACK", 350, 340, 260, 44, COLORS["panel2"], SMALL)
        if game_started and not mp["on"]:
            draw_text("Starting a match replaces your current game in memory (your saves are safe).", 190, 410, COLORS["red"], TINY)
        draw_text(mp["err"], 200, 450, (240, 130, 110), SMALL)
    elif sc in ("host", "wait"):
        if sc == "host":
            draw_text("Tell the others to JOIN. Your address: %s" % mp_local_ip(), 230, 90, COLORS["white"], SMALL)
        else:
            draw_text("Connected. Waiting for the host to start...", 280, 90, COLORS["white"], SMALL)
        for i, sl in enumerate(mp["slots"]):
            y = 130 + i * 62
            panel((120, y, 720, 52))
            pygame.draw.rect(canvas, MP_COLORS[i], (128, y + 8, 14, 36), border_radius=3)
            draw_text("%d. %s" % (i + 1, mp_slot_label(i, sl)), 156, y + 14, COLORS["white"], SMALL)
            if sc == "host" and i > 0 and sl["kind"] != "human":
                nxt = {"open": "SET BOT", "bot": "CLOSE", "closed": "OPEN"}[sl["kind"]]
                button("MPS_%d" % i, nxt, 700, y + 6, 130, 40, COLORS["panel2"], TINY)
        if sc == "host":
            ok = mp_host_can_start()
            button("MPL_START", "START MATCH" if ok else "NEED 2 PLAYERS", 350, 400, 260, 50,
                   COLORS["green"] if ok else COLORS["grey"], SMALL)
        button("MPL_LEAVE", "LEAVE", 350, 470, 260, 44, COLORS["panel2"], SMALL)
        draw_text(mp["err"], 200, 540, (240, 130, 110), SMALL)
    elif sc == "join":
        draw_text("Hosts found on your network (tap to join):", 60, 80, COLORS["white"], SMALL)
        for n, (ip, v) in enumerate(list(mp["found"].items())[:3]):
            button("MPJ_" + ip, "%s  (%s players)  %s" % (v[0], v[1], ip), 60, 108 + n * 50, 480, 42, COLORS["blue"], SMALL)
        if not mp["found"]:
            draw_text("Searching... (if nothing appears, type the host's address)", 60, 112, COLORS["grey"], TINY)
        draw_text("Host address:", 60, 270, COLORS["white"], SMALL)
        pygame.draw.rect(canvas, (20, 24, 20), (60, 296, 300, 44), border_radius=6)
        draw_text(mp["ip_text"] + "_", 70, 306, COLORS["gold"], FONT)
        for i, ch in enumerate("1234567890."):
            col, row = i % 3, i // 3
            button("MPK_" + ch, ch, 400 + col * 70, 270 + row * 56, 64, 50, COLORS["panel2"], FONT)
        button("MPK_DEL", "DEL", 400 + 2 * 70, 270 + 3 * 56, 64, 50, COLORS["red"], SMALL)
        button("MPL_CONNECT", "CONNECT", 60, 360, 300, 52, COLORS["green"], SMALL)
        button("MPL_LEAVE", "BACK", 60, 440, 300, 44, COLORS["panel2"], SMALL)
        draw_text(mp["err"], 60, 500, (240, 130, 110), SMALL)

def mp_rel_text(s):
    r = mp_rel(mp["slot"], s)
    return {"WAR": "AT WAR", "ALLY": "ALLIED", "PEACE": "peace", "SELF": "you"}[r]

def draw_mp_diplo():
    canvas.fill((38, 42, 36))
    draw_topbar()
    d = mp["diplo"]
    if d["trade"] is not False and d["trade"] is not None:
        return draw_mp_trade()
    draw_text("RIVALS", 28, 62, COLORS["gold"], FONT)
    draw_text("Elapsed %d:%02d   Economy x%.0f" % (mp["elapsed"] // 60, mp["elapsed"] % 60, MP_PACE) if mp_is_host() else
              "Economy x%.0f" % MP_PACE, 700, 70, COLORS["grey"], TINY)
    me = mp["slot"]
    for i, sl in enumerate(mp["slots"]):
        if sl["kind"] not in ("human", "bot"):
            continue
        y = 96 + i * 78
        panel((20, y, 920, 70))
        pygame.draw.rect(canvas, MP_COLORS[i], (28, y + 8, 12, 54), border_radius=3)
        alive = mp["alive"][i] if i < len(mp["alive"]) else True
        pl = mp["pl"][i] if i < len(mp["pl"]) else {}
        draw_text(sl["name"] + ("  (YOU)" if i == me else "") + ("" if sl["kind"] == "human" else "  [bot]"), 50, y + 6,
                  COLORS["white"] if alive else COLORS["grey"], SMALL)
        draw_text("Lands %d   Army %d" % (pl.get("tiles", 0), pl.get("army", 0)) if alive else "ELIMINATED",
                  50, y + 30, COLORS["grey"], TINY)
        if i == me or not alive:
            continue
        r = mp_rel(me, i)
        draw_text(mp_rel_text(i).upper(), 290, y + 22, {"WAR": (240, 110, 90), "ALLY": (130, 220, 130)}.get(r, COLORS["white"]), SMALL)
        if r == "ALLY":
            button("MPD_BREAK_%d" % i, "END ALLIANCE", 400, y + 14, 150, 42, COLORS["panel2"], TINY)
        elif r == "WAR":
            button("MPD_PEACE_%d" % i, "PROPOSE PEACE", 400, y + 14, 150, 42, COLORS["blue"], TINY)
        else:
            button("MPD_WAR_%d" % i, "DECLARE WAR", 400, y + 14, 150, 42, COLORS["red"], TINY)
            button("MPD_ALLY_%d" % i, "PROPOSE ALLIANCE", 560, y + 14, 170, 42, COLORS["green"], TINY)
        if sl["kind"] == "human" and r != "WAR":
            button("MPD_TRADE_%d" % i, "TRADE", 750, y + 14, 90, 42, COLORS["panel2"], TINY)
    draw_text("Take a rival's capital to knock them out. Allies cannot be attacked; a war must be declared first.", 28, 420, COLORS["grey"], TINY)
    for n, line in enumerate(mp["log"][-5:]):
        draw_text(line[:110], 28, 450 + n * 20, COLORS["white"], TINY)

def draw_mp_trade():
    d = mp["diplo"]
    to = d["trade"]
    draw_text("TRADE WITH " + mp_pname(to).upper(), 28, 62, COLORS["gold"], FONT)
    draw_text("YOU GIVE", 150, 104, COLORS["white"], SMALL)
    draw_text("YOU WANT", 560, 104, COLORS["white"], SMALL)
    for i, k in enumerate(RES_KEYS):
        y = 140 + i * 56
        draw_text("%s (have %d)" % (k, resources[k]), 30, y + 12, COLORS["grey"], TINY)
        button("MPTG%d-" % i, "-", 190, y, 50, 44, COLORS["panel2"], FONT)
        draw_text(str(d["give"].get(k, 0)), 262, y + 10, COLORS["white"], FONT)
        button("MPTG%d+" % i, "+", 340, y, 50, 44, COLORS["panel2"], FONT)
        button("MPTW%d-" % i, "-", 590, y, 50, 44, COLORS["panel2"], FONT)
        draw_text(str(d["want"].get(k, 0)), 662, y + 10, COLORS["white"], FONT)
        button("MPTW%d+" % i, "+", 740, y, 50, 44, COLORS["panel2"], FONT)
    button("MPT_SEND", "SEND OFFER", 250, 440, 220, 48, COLORS["green"], SMALL)
    button("MPT_X", "CANCEL", 500, 440, 220, 48, COLORS["panel2"], SMALL)
    draw_text("Goods you give are held until they answer. Trades are instant: no convoys.", 250, 500, COLORS["grey"], TINY)

def draw_mp_end():
    canvas.fill((28, 30, 26))
    ov = mp["over"]
    me = mp["slot"]
    if ov:
        if me in ov["win"]:
            head, col = ("ALLIED VICTORY!" if ov.get("allied") else "VICTORY!"), COLORS["gold"]
            sub = "Every rival capital has fallen."
        else:
            head, col = "DEFEAT", (240, 110, 90)
            sub = "The winner: " + ", ".join(mp_pname(s) for s in ov["win"])
    else:
        head, col = "YOUR CAPITAL HAS FALLEN", (240, 110, 90)
        sub = "You are out of the match, but it goes on."
    draw_text(head, 480 - len(head) * 14, 170, col, TITLE)
    draw_text(sub, 480 - len(sub) * 6, 240, COLORS["white"], SMALL)
    if not ov:
        button("MPE_WATCH", "WATCH THE MATCH", 340, 320, 280, 48, COLORS["blue"], SMALL)
    button("MPE_LEAVE", "LEAVE MATCH", 340, 390, 280, 48, COLORS["panel2"], SMALL)

def draw_spectate():
    global battle
    sp = mp["spec"]
    if not sp:
        set_state("KINGDOM")
        return
    saved = battle
    battle = sp["b"]
    try:
        draw_battle()
    finally:
        battle = saved
    pygame.draw.rect(canvas, (150, 40, 36), (250, 58, 460, 26), border_radius=6)
    draw_text("LIVE: %s attacks %s" % (sp["aname"], sp["b"]["name"]), 262, 63, COLORS["white"], SMALL)
    button("MP_SPEC_BACK", "LEAVE VIEW", 730, 56, 120, 30, COLORS["panel2"], TINY)

def draw_mp_overlay():
    if not mp["on"] or state in ("MENU", "MPLOBBY"):
        return
    if mp["spec"] and state != "SPEC":
        pygame.draw.rect(canvas, (150, 40, 36), (14, 520, 250, 32), border_radius=6)
        draw_text("BATTLE AT YOUR LAND - WATCH", 22, 527, COLORS["white"], TINY)
        buttons["MP_SPEC_OPEN"] = pygame.Rect(14, 520, 250, 32)
    modal = None
    if mp["props"]:
        pr = mp["props"][0]
        what = "an ALLIANCE" if pr["act"] == "ALLY" else "PEACE"
        modal = ("%s proposes %s." % (mp_pname(pr["from"]), what), "MPP")
    elif mp["trades"]:
        tr = mp["trades"][0]
        modal = ("%s offers %s for %s." % (mp_pname(tr["from"]), cost_text(tr["give"]) or "nothing",
                                          cost_text(tr["want"]) or "nothing"), "MPR")
    if modal:
        buttons["MP_BG"] = pygame.Rect(0, 0, LOGICAL_W, LOGICAL_H)
        pygame.draw.rect(canvas, (0, 0, 0), (250, 190, 460, 170), border_radius=10)
        pygame.draw.rect(canvas, COLORS["gold"], (250, 190, 460, 170), 2, border_radius=10)
        draw_text(modal[0][:56], 266, 208, COLORS["white"], SMALL)
        if len(modal[0]) > 56:
            draw_text(modal[0][56:112], 266, 232, COLORS["white"], SMALL)
        button(modal[1] + "_Y", "ACCEPT", 280, 290, 190, 48, COLORS["green"], SMALL)
        button(modal[1] + "_N", "DECLINE", 490, 290, 190, 48, COLORS["red"], SMALL)

# ==================== buttons ====================

def mp_button(key):
    global state
    if key == "M_MP":
        mp_reset()
        mp["screen"] = "menu"
        state = "MPLOBBY"
        return True
    if key == "NAV_DIPLO":
        state = "MPDIPLO"
        return True
    if state == "SPEC" and not key.startswith("MP") and not key.startswith("NAV_"):
        return True
    if mp["on"] and (mp["props"] or mp["trades"]) and key not in ("MPP_Y", "MPP_N", "MPR_Y", "MPR_N", "MP_BG"):
        return True                                           # a question must be answered first
    if not key.startswith("MP") or key == "MP_BG":
        return key == "MP_BG"
    d = mp["diplo"]
    if key == "MPL_BACK":
        state = "MENU"
    elif key == "MPL_HOST":
        mp_host_start_lobby()
    elif key == "MPL_JOIN":
        mp_join_listen()
    elif key == "MPL_LEAVE":
        if mp["screen"] == "join":
            mp_reset()
            mp["screen"] = "menu"
        else:
            mp_leave_lobby()
    elif key.startswith("MPS_"):
        mp_host_cycle_slot(int(key[4:]))
    elif key == "MPL_START":
        mp_host_start()
    elif key.startswith("MPJ_"):
        mp_connect(key[4:])
    elif key == "MPL_CONNECT":
        mp_connect(mp["ip_text"])
    elif key == "MPK_DEL":
        mp["ip_text"] = mp["ip_text"][:-1]
    elif key.startswith("MPK_"):
        if len(mp["ip_text"]) < 15:
            mp["ip_text"] += key[4:]
    elif key.startswith("MPD_"):
        _p, act, i = key.split("_")
        i = int(i)
        if act == "TRADE":
            d["trade"], d["give"], d["want"] = i, {}, {}
        else:
            mp_to_host({"t": "DIPLO", "act": act, "to": i})
    elif key.startswith("MPTG") or key.startswith("MPTW"):
        i, sign = int(key[4]), key[5]
        k = RES_KEYS[i]
        side = d["give"] if key[3] == "G" else d["want"]
        v = side.get(k, 0) + (50 if sign == "+" else -50)
        cap = resources[k] if key[3] == "G" else 5000
        side[k] = int(clamp(v, 0, cap))
    elif key == "MPT_SEND":
        mp_send_trade(d["trade"])
    elif key == "MPT_X":
        d["trade"] = False
    elif key in ("MPP_Y", "MPP_N") and mp["props"]:
        mp_prop_answer(mp["props"][0], key == "MPP_Y")
    elif key in ("MPR_Y", "MPR_N") and mp["trades"]:
        mp_trade_answer(mp["trades"][0], key == "MPR_Y")
    elif key == "MP_SPEC_OPEN":
        if mp["spec"]:
            reset_camera()
            state = "SPEC"
    elif key == "MP_SPEC_BACK":
        state = "KINGDOM"
    elif key == "MPE_WATCH":
        state = "MPDIPLO"
    elif key == "MPE_LEAVE":
        mp_leave()
    return True

def mp_leave_lobby():
    global state
    if mp["role"] == "client" and mp["link"]:
        mp["link"].send({"t": "LEAVE"})
        mp["link"].flush()
    mp_reset()
    mp["screen"] = "menu"

def mp_leave_quiet():
    # Starting another game while a match runs: drop out of the match first.
    if mp["role"] == "client" and mp["link"]:
        mp["link"].send({"t": "LEAVE"})
        mp["link"].flush()
    mp_reset()

# -------------------- INPUT / INTERACTION -------------------

def select_settlement_tile(pos):
    for y in range(SET_H):
        for x in range(SET_W):
            if tile_rect(x, y).collidepoint(pos):
                return x, y
    return None

map_tap = [0, None]

def select_map_tile(pos):
    for y in range(MAP_H):
        for x in range(MAP_W):
            r = map_rect(x, y)
            if r.collidepoint(pos):
                return x, y
    return None

SCROLL_PAIRS = (("DD_UP", "DD_DN"), ("HELP_UP", "HELP_DN"), ("A_UP", "A_DN"),
                ("ARMY_UP", "ARMY_DN"), ("TERR_UP", "TERR_DN"))
_drag_acc = [0.0]

def drag_scroll(dy):
    # Drag a finger (or the mouse wheel) up to move a list down; one list step per ~26 px.
    _drag_acc[0] += dy

def apply_drag_scroll():
    for up, dn in SCROLL_PAIRS:
        if up in buttons and dn in buttons:
            while _drag_acc[0] <= -26.0:
                _drag_acc[0] += 26.0
                handle_button(dn)
            while _drag_acc[0] >= 26.0:
                _drag_acc[0] -= 26.0
                handle_button(up)
            return
    _drag_acc[0] = 0.0

def handle_button(key):
    global state, armory_tab, selected_quality, selected_item
    global res_view, tech_tier, selected_strategy, armory_scroll, craft_scroll
    global market_scroll, sel_tile, dd_cat, dd_scroll, demolish_confirm
    global battle, battle_paused, battle_speed, attack_share, res_panel, terr_panel, terr_tab, inspect_kind, map_layer, map_leg_sel
    if bw_button(key) or ai_button(key) or atlas_button(key) or play_click(key) or mp_button(key) or cmd_edit_button(key) or merc_button(key) or qrf_button(key) or menu_button(key) or numpad_button(key) or econ_button(key) or army_button(key) or help_button(key) or settle_button(key):
        return
    if key == "QUIT":
        quit_game()
    elif key == "NAV_KINGDOM":
        state = "KINGDOM"
    elif key == "NAV_RECRUIT":
        state = "RECRUIT"
    elif key == "NAV_ARMORY":
        state = "ARMORY"
    elif key == "NAV_TECH":
        state = "TECH"
    elif key == "NAV_MAP":
        state = "MAP"
    elif key == "NAV_BATTLE":
        state = "BATTLE"
    elif key == "DD_CLOSE":
        sel_tile = None
        demolish_confirm = False
        inspect_kind = None
    elif key == "DD_UP":
        dd_scroll = max(0, dd_scroll - 1)
    elif key == "DD_DN":
        dd_scroll += 1
    elif key.startswith("DD_CAT_"):
        dd_cat = int(key[7:])
        dd_scroll = 0
        inspect_kind = None
    elif key.startswith("INSPECT_"):
        inspect_kind = None if key == "INSPECT_BACK" else key[8:]
    elif key.startswith("CONSTRUCT_"):
        if sel_tile and settlement[sel_tile[1]][sel_tile[0]] is None:
            start_construction(key[10:], sel_tile[0], sel_tile[1])
        inspect_kind = None
    elif key == "UPG_BLD":
        if sel_tile:
            start_upgrade(sel_tile[0], sel_tile[1])
    elif key == "FIX_BLD":
        if sel_tile:
            repair_building(sel_tile[0], sel_tile[1])
    elif key == "DEMO_BLD":
        if sel_tile:
            if demolish_confirm:
                demolish_building(sel_tile[0], sel_tile[1])
                demolish_confirm = False
            else:
                demolish_confirm = True
                notify("Tap DEMOLISH again to confirm.")
    elif key.startswith("RECRUIT_"):
        _, unit, amount = key.split("_")
        recruit(unit, int(amount))
    elif key.startswith("DRILL_"):
        _, unit, amount = key.split("_")
        drill(unit, int(amount))
    elif key == "EMUSTER":
        emergency_muster()
    elif key == "B_SOUND":
        settings["sound"] = not settings["sound"]
        notify("Sound " + ("on." if settings["sound"] else "off."))
    elif key == "A_UP":
        if armory_tab == "Inventory":
            armory_scroll = max(0, armory_scroll - 1)
        elif armory_tab == "Craft":
            craft_scroll = max(0, craft_scroll - 1)
        elif armory_tab == "Trade":
            market_scroll = max(0, market_scroll - 1)
    elif key == "A_DN":
        if armory_tab == "Inventory":
            armory_scroll = min(armory_scroll + 1, max(0, len(inventory) - 10))
        elif armory_tab == "Craft":
            craft_scroll = min(craft_scroll + 1, max(0, len(ITEMS) - 9))
        elif armory_tab == "Trade":
            market_scroll = min(market_scroll + 1, max(0, len(MARKET_ITEMS) - 9))
    elif key.startswith("ATAB_"):
        armory_tab = key[5:]
    elif key == "QUALITY":
        selected_quality = quality_modes[(quality_modes.index(selected_quality) + 1) % len(quality_modes)]
    elif key.startswith("SELITEM_"):
        selected_item = key[8:]
        notify("Selected " + selected_item)
    elif key.startswith("CRAFT_"):
        q0 = len(production_queue)
        craft_item(key[6:])
        if len(production_queue) > q0:
            tutorial_done["craft"] = True
    elif key.startswith("BUY_"):
        match = next((x for x in MARKET_ITEMS if x[0] == key[4:]), None)
        if match:
            buy_market_item(*match)
    elif key.startswith("IMPORT_"):
        match = next((x for x in MARKET_ITEMS if x[0] == key[7:]), None)
        if match:
            import_item(*match)
    elif key.startswith("REPAIR_"):
        repair_item(key[7:])
    elif key.startswith("SMELT_"):
        smelt_item(key[6:])
        smelt_queue[:] = [n for n in smelt_queue if n in inventory]
    elif key in ("RES_VIEW_D", "RES_VIEW_M"):
        res_view = "DOCT" if key == "RES_VIEW_D" else "METAL"
    elif key.startswith("DOC_") and key[4:] in DOC_INDEX:
        nid = key[4:]
        cost = DOC_INDEX[nid][2][3]
        if nid in doctrine:
            pass
        elif not doc_open(nid):
            notify("Learn the previous node of this strand first.")
        elif can_pay(cost):
            pay(cost)
            doctrine.add(nid)
            notify("Doctrine learned: " + DOC_INDEX[nid][2][1])
        else:
            notify("Doctrine needs: " + missing_text(cost))
    elif key == "RESEARCH_TIER":
        next_tier = tech_tier + 1
        if next_tier >= len(tech_names):
            return
        cost = tech_costs[next_tier]
        if can_pay(cost):
            pay(cost)
            tech_tier = next_tier
            notify("Unlocked " + tech_names[tech_tier])
        else:
            notify("Research needs: " + missing_text(cost) + " (RAW MATERIALS in TREASURY).")
    elif key == "CONQUER":
        start_conquest()
    elif key.startswith("LAYER_"):
        map_layer = key[6:]
    elif key.startswith("MAPLEG_"):
        v = key[7:]
        map_leg_sel = None if v == "NONE" else (int(v) if v.isdigit() else v)
    elif key == "TERR_OPEN":
        terr_panel = True
    elif key in ("TERR_CLOSE", "TERR_BG"):
        terr_panel = False
    elif key.startswith("TERR_TAB_"):
        terr_tab = int(key[9:])
    elif key == "MZ_IN":
        zoom_map(1.3)
    elif key == "MZ_OUT":
        zoom_map(1 / 1.3)
    elif key == "MZ_RESET":
        map_cam.update({"z": 1.0, "ox": 0.0, "oy": 0.0})
    elif key == "RES_OPEN":
        res_panel = True
    elif key in ("RES_CLOSE", "RES_CLOSE_BG"):
        res_panel = False
    elif key == "SHARE":
        attack_share = {100: 75, 75: 50, 50: 25, 25: 100}.get(attack_share, 100)
    elif key == "B_PAUSE":
        battle_paused = not battle_paused
    elif key == "B_SPEED":
        battle_speed = {1: 2, 2: 4, 4: 1}.get(battle_speed, 1)
    elif key == "B_ZOOMIN":
        zoom_camera(1.25)
    elif key == "B_ZOOMOUT":
        zoom_camera(0.8)
    elif key in ("B_LEFT", "B_RIGHT", "B_UP", "B_DOWN"):
        step = 70.0 / cam["zoom"]
        pan_camera({"B_LEFT": -step, "B_RIGHT": step}.get(key, 0),
                   {"B_UP": -step, "B_DOWN": step}.get(key, 0))
    elif key == "B_RESET":
        reset_camera()
    elif key == "B_FORM":
        if battle is not None:
            cur = overlay_visible(battle)
            battle["ov_toggle"] = not cur
    elif key == "B_SKIP":
        if battle and battle["result"] is None:
            battle["skipping"] = True
            battle["skip_steps"] = 0
    elif key == "B_CONTINUE":
        battle = None
        state = "MAP"
        if bg_battles:
            switch_battle(0)
            state = "BATTLE"
    elif key.startswith("BSW_"):
        switch_battle(int(key[4:]))

def handle_click(pos):
    global sel_tile, dd_scroll, demolish_confirm, selected_tile, commander_target
    if numpad is not None:
        for key, rect in reversed(list(buttons.items())):
            if key.startswith("NP_") and rect.collidepoint(pos):
                handle_button(key)
                return
        return
    # Buttons are tested first, topmost (last drawn) wins.
    for key, rect in reversed(list(buttons.items())):
        if rect.collidepoint(pos):
            handle_button(key)
            return
    for rect in blockers:
        if rect.collidepoint(pos):
            return
    if state == "KINGDOM":
        tile = select_settlement_tile(pos)
        if tile:
            x, y = tile
            sel_tile = tile
            dd_scroll = 0
            demolish_confirm = False
            if settlement[y][x] is None:
                commander_target = [float(x), float(y)]
    elif state == "MAP":
        tile = select_map_tile(pos)
        if tile and MAP_VIEW[0] <= pos[0] < MAP_VIEW[0] + MAP_VIEW[2] and MAP_VIEW[1] <= pos[1] < MAP_VIEW[1] + MAP_VIEW[3]:
            now = pygame.time.get_ticks()
            if tile == selected_tile and now - map_tap[0] < 450 and map_tap[1] == tile:
                zoom_map(1.0 if map_cam["z"] >= 2.4 else 1.8, pos[0], pos[1])      # double-tap zooms in
            selected_tile = tile
            map_tap[0], map_tap[1] = now, tile

# -------------------- MAIN LOOP -----------------------------

def quit_game():
    mp_close_net()
    if autosave_ok():
        save_game("auto", True)
    save_settings()
    pygame.quit()
    sys.exit()

INITIAL_JSON = json.dumps(snapshot())
running = True
quota_check_timer = 0.0
last_click = (-1000, (0, 0))
drag_pos = None

def queue_click(pos, sink):
    global last_click
    now = pygame.time.get_ticks()
    # Touch screens can report both finger and mouse events; ignore the twin.
    if now - last_click[0] < 150 and abs(pos[0] - last_click[1][0]) < 20 \
            and abs(pos[1] - last_click[1][1]) < 20:
        return
    last_click = (now, pos)
    sink.append(pos)

press = {"pos": None, "moved": 0.0}

while running:
    dt = min(clock.tick(settings["fps"]) / 1000.0, 0.05)
    buttons.clear()
    del blockers[:]
    mp_poll(dt)
    gdt = dt * MP_PACE if mp["on"] else dt

    if state not in ("MENU", "SETTINGS", "MODS", "BSET", "MPLOBBY"):
        autosave_tick(dt)
        if game_started:
            playtime += dt
        update_realm(gdt)
        update_economy(gdt)
        sample_resources(gdt)
        update_production(gdt)
        update_construction(gdt)
        update_commander(gdt)
        message_timer = max(0, message_timer - dt)
        year_timer += gdt
        if year_timer >= 60:
            year += 1
            year_timer -= 60
            # Each game year advances trade contracts.
            update_trade()
            refresh_candidates()
            veteran_year()
            merc_year()
        # Standing production quotas are checked once per five seconds.
        quota_check_timer += dt
        if quota_check_timer >= 5.0:
            quota_check_timer -= 5.0
            auto_export()
            for name, target in quota_targets.items():
                current = inventory.get(name, {}).get("count", 0)
                already_queued = sum(1 for j in production_queue if j["name"] == name)
                goal = target + (10 if name in export_flags else 0)
                if current + already_queued < goal and name in ITEMS:
                    slot, tier, workshop, cost, secs, metal = ITEMS[name]
                    if tier <= tech_tier and workshop_available(workshop) and can_pay(cost):
                        craft_item(name)
    audio_tick()
    update_fast_jobs(0.006 if state == "BATTLE" else 0.014)
    if state == "BATTLE":
        update_battle(dt)
    if bg_battles or (battle is not None and state not in ("BATTLE", "DEPLOY")):
        update_bg_battles(dt)

    pending_clicks = []
    for event in pygame.event.get():
        # A tap counts when the finger lifts and has not dragged; this keeps scrolling from pressing things.
        if event.type == pygame.MOUSEMOTION and event.buttons[0] and press["pos"] is not None:
            press["moved"] += abs(event.rel[0]) / SCALE_X + abs(event.rel[1]) / SCALE_Y
        elif event.type == pygame.FINGERMOTION and press["pos"] is not None:
            press["moved"] += abs(event.dx) * LOGICAL_W + abs(event.dy) * LOGICAL_H
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if state == "MENU":
                    running = False
                elif state == "MPLOBBY":
                    handle_button("MPL_LEAVE" if mp["screen"] != "menu" else "MPL_BACK")
                elif state in ("SETTINGS", "MODS", "BSET"):
                    handle_button({"SETTINGS": "S_BACK", "MODS": "S_BACK2", "BSET": "S_BACK3"}[state])
                elif state == "HELP":
                    handle_button("HELP_BACK")
                elif state == "DEPLOY":
                    handle_button("DP_START")
                else:
                    state = "KINGDOM"
                    sel_tile = None
            elif event.key == pygame.K_UP and state == "ARMORY":
                handle_button("A_UP")
            elif event.key == pygame.K_DOWN and state == "ARMORY":
                handle_button("A_DN")
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                press["pos"] = screen_to_canvas(event.pos)
                press["moved"] = 0.0
        elif event.type == pygame.FINGERDOWN:
            press["pos"] = touch_to_canvas(event)
            press["moved"] = 0.0
        elif event.type in (pygame.MOUSEBUTTONUP, pygame.FINGERUP):
            if event.type == pygame.FINGERUP or getattr(event, "button", 1) == 1:
                if press["pos"] is not None and press["moved"] < 14.0:
                    queue_click(press["pos"], pending_clicks)
                press["pos"] = None
        elif event.type == pygame.MOUSEMOTION and state not in ("BATTLE", "MAP", "SPEC") and event.buttons[0] \
                and not getattr(event, "touch", False):
            drag_scroll(event.rel[1] / SCALE_Y)
        elif event.type == pygame.FINGERMOTION and state not in ("BATTLE", "MAP", "SPEC"):
            drag_scroll(event.dy * LOGICAL_H)
        elif event.type == pygame.MOUSEMOTION and state == "MAP":
            if event.buttons[0] and map_cam["z"] > 1.0 and not getattr(event, "touch", False) \
                    and pygame.Rect(*MAP_VIEW).collidepoint(screen_to_canvas(event.pos)):
                pan_map(event.rel[0] / SCALE_X, event.rel[1] / SCALE_Y)
        elif event.type == pygame.FINGERMOTION and state == "MAP":
            if map_cam["z"] > 1.0 and pygame.Rect(*MAP_VIEW).collidepoint(touch_to_canvas(event)):
                pan_map(event.dx * LOGICAL_W, event.dy * LOGICAL_H)
        elif event.type == pygame.MOUSEMOTION:
            if state in ("BATTLE", "SPEC") and event.buttons[0] \
                    and not getattr(event, "touch", False):
                p = screen_to_canvas(event.pos)
                if FIELD.collidepoint(p):
                    pan_camera(-event.rel[0] / SCALE_X / cam["zoom"],
                               -event.rel[1] / SCALE_Y / cam["zoom"])
        elif event.type == pygame.FINGERMOTION:
            if state in ("BATTLE", "SPEC") and FIELD.collidepoint(touch_to_canvas(event)):
                pan_camera(-event.dx * LOGICAL_W / cam["zoom"],
                           -event.dy * LOGICAL_H / cam["zoom"])
        elif event.type == pygame.MOUSEWHEEL:
            if state not in ("BATTLE", "MAP", "SPEC"):
                drag_scroll(event.y * 26.0)
            elif state in ("BATTLE", "SPEC"):
                zoom_camera(1.15 if event.y > 0 else 0.87)
            elif state == "MAP":
                zoom_map(1.15 if event.y > 0 else 0.87)

    if state == "MENU":
        draw_menu()
    elif state == "SETTINGS":
        draw_settings()
    elif state == "BSET":
        draw_bset()
    elif state == "MODS":
        draw_mods()
    elif state == "KINGDOM":
        draw_kingdom()
    elif state == "RECRUIT":
        draw_recruitment()
    elif state == "ARMORY":
        draw_armory()
    elif state == "TECH":
        draw_research()
    elif state == "MAP":
        draw_world_map()
    elif state == "ATLAS":
        draw_atlas()
    elif state == "AIDIP":
        draw_ai_diplo()
    elif state == "DEPLOY":
        draw_deploy()
    elif state == "ECON":
        draw_econ()
    elif state == "ARMY":
        draw_army()
    elif state == "BATTLE":
        draw_battle()
    elif state == "SPEC":
        draw_spectate()
    elif state == "CMDEDIT":
        draw_cmd_edit()
    elif state == "MPLOBBY":
        draw_mp_lobby()
    elif state == "MPDIPLO":
        draw_mp_diplo()
    elif state == "MPEND":
        draw_mp_end()
    elif state == "HELP":
        draw_help()
    draw_ping_banner()
    draw_mp_overlay()
    if terr_panel and state == "MAP":
        draw_terr_panel()
    if res_panel and state != "BATTLE":
        draw_res_panel()
    if numpad is not None:
        draw_numpad()

    # Dispatch clicks only after drawing, when this frame's buttons are registered.
    apply_drag_scroll()
    for click_pos in pending_clicks:
        handle_click(click_pos)

    # Render status message after the screen contents.
    draw_notice()
    if settings["smooth"]:
        scaled = pygame.transform.smoothscale(canvas, (DRAW_W, DRAW_H))
    else:
        scaled = pygame.transform.scale(canvas, (DRAW_W, DRAW_H))
    screen.blit(scaled, (OFFSET_X, OFFSET_Y))
    pygame.display.flip()

quit_game()
