Scriptname Assault:RiderLog extends ActiveMagicEffect
{Test logger for the Assault Frame (owner, 2026-12-04). Runs while an Armor option is worn. On equip it reports what is worn and which riders are on you; while you fight it reports which
 on-hit effects land on your combat targets. Messages show on screen and go to the Papyrus log (Debug.Trace). Remove it by building with ASSAULT_TEST_LOG=0.}

int Property PollTimer = 1 AutoReadOnly

Actor wearer
bool active
string lastSeen
string currentOption
bool inFight
bool seenBleed
bool seenPoison
bool seenRadiation

; ids are the plugin's own, as local ids (the low 24 bits): perks 0xD01 bleed, 0xD09 poison, 0xD11 radiation; the robot's energy perk and value are in DLCRobot.esm.
Event OnEffectStart(Actor akTarget, Actor akCaster)
	If akTarget != Game.GetPlayer()
		Return
	EndIf
	wearer = akTarget
	active = true
	lastSeen = ""
	Report()
	StartTimer(0.5, PollTimer)
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	active = false
	CancelTimer(PollTimer)
EndEvent

; From the console: cgf "Assault:RiderLog.SpawnGhouls" 5   puts that many feral ghouls beside you (the same as player.placeatme 0022B62D 5)
Function SpawnGhouls(int count) global
	Game.GetPlayer().PlaceAtMe(Game.GetFormFromFile(0x22B62D, "Fallout4.esm"), count)
EndFunction

Function Say(string text)
	Debug.Notification(text)
	Debug.Trace("AssaultLog: " + text)
EndFunction

string Function Option()
	; the marker keywords, one per Armor option (plugin ids 0xD40 and up, in the plugin's option order)
	string[] names = new string[12]
	names[0] = "Armored"
	names[1] = "Actuated"
	names[2] = "Hydraulic"
	names[3] = "Voltaic"
	names[4] = "Invader"
	names[5] = "Infiltrator"
	names[6] = "Grim"
	names[7] = "Merciless"
	names[8] = "Devil"
	names[9] = "Gorgon"
	names[10] = "Fury"
	names[11] = "Warmonger"
	int i = 0
	While i < 12
		Keyword k = Game.GetFormFromFile(0x0D40 + i, "Assault.esp") as Keyword
		If k && wearer.WornHasKeyword(k)
			return names[i]
		EndIf
		i += 1
	EndWhile
	return "no option found"
EndFunction

bool Function Expects(string effect)
	; the riders each option should deliver on a melee hit (tiers.md)
	If effect == "bleed"
		return currentOption == "Devil" || currentOption == "Merciless" || currentOption == "Gorgon" || currentOption == "Fury" || currentOption == "Warmonger"
	ElseIf effect == "poison"
		return currentOption == "Grim" || currentOption == "Devil" || currentOption == "Fury"
	EndIf
	return currentOption == "Merciless" || currentOption == "Fury" || currentOption == "Warmonger"      ; radiation
EndFunction

string Function Verdict(string effect, bool seen)
	If seen && Expects(effect)
		return effect + ": SEEN (expected)\n"
	ElseIf seen
		return effect + ": seen, NOT expected for " + currentOption + "\n"
	ElseIf Expects(effect)
		return effect + ": NOT SEEN (expected)\n"
	EndIf
	return effect + ": not seen (not expected)\n"
EndFunction

Function Summary()
	string text = "Fight over (" + currentOption + ")\n" + Verdict("bleed", seenBleed) + Verdict("poison", seenPoison) + Verdict("radiation", seenRadiation) \
		+ "Only melee hits carry these. Radiation may be too brief to see."
	Debug.Trace("AssaultLog: " + text)
	Debug.MessageBox(text)
	seenBleed = false
	seenPoison = false
	seenRadiation = false
EndFunction

Function Report()
	Armor frame = Game.GetFormFromFile(0x0920, "Assault.esp") as Armor
	bool worn = frame && wearer.IsEquipped(frame)
	string perks = ""
	If wearer.HasPerk(Game.GetFormFromFile(0x0D01, "Assault.esp") as Perk)
		perks += " bleed"
	EndIf
	If wearer.HasPerk(Game.GetFormFromFile(0x0D09, "Assault.esp") as Perk)
		perks += " poison"
	EndIf
	If wearer.HasPerk(Game.GetFormFromFile(0x0D11, "Assault.esp") as Perk)
		perks += " radiation"
	EndIf
	If wearer.HasPerk(Game.GetFormFromFile(0x1291, "DLCRobot.esm") as Perk)
		perks += " energy"
	EndIf
	If perks == ""
		perks = " none"
	EndIf
	float energy = wearer.GetValue(Game.GetFormFromFile(0x1292, "DLCRobot.esm") as ActorValue)
	string fields = ""
	If wearer.HasMagicEffect(Game.GetFormFromFile(0xBA468, "Fallout4.esm") as MagicEffect)
		fields += " EMP-field"
	EndIf
	If fields == ""
		fields = " none"
	EndIf
	currentOption = Option()
	string text = "Assault Frame worn: " + worn + "\nOption: " + currentOption + "\nRiders:" + perks + "\nEnergy value: " + energy + "\nFields:" + fields \
		+ "\nSTR " + wearer.GetValue(Game.GetFormFromFile(0x2C2, "Fallout4.esm") as ActorValue) + "  END " + wearer.GetValue(Game.GetFormFromFile(0x2C4, "Fallout4.esm") as ActorValue) \
		+ "  PER " + wearer.GetValue(Game.GetFormFromFile(0x2C3, "Fallout4.esm") as ActorValue) + "  AGI " + wearer.GetValue(Game.GetFormFromFile(0x2C7, "Fallout4.esm") as ActorValue)
	Debug.Trace("AssaultLog: " + text)
	Debug.MessageBox(text)
EndFunction

Event OnTimer(int aiTimerID)
	If aiTimerID != PollTimer || !active
		Return
	EndIf
	Actor[] targets = wearer.GetAllCombatTargets()
	string seen = ""
	int i = 0
	While i < targets.Length
		Actor t = targets[i]
		If t
			string found = ""
			If t.HasMagicEffect(Game.GetFormFromFile(0x2387E2, "Fallout4.esm") as MagicEffect)
				found += " bleed"
			EndIf
			If t.HasMagicEffect(Game.GetFormFromFile(0x856FA, "Fallout4.esm") as MagicEffect)
				found += " poison"
			EndIf
			If t.HasMagicEffect(Game.GetFormFromFile(0xDCDFA, "Fallout4.esm") as MagicEffect)
				found += " radiation"
			EndIf
			If t.HasMagicEffect(Game.GetFormFromFile(0x2387E2, "Fallout4.esm") as MagicEffect)
				seenBleed = true
			EndIf
			If t.HasMagicEffect(Game.GetFormFromFile(0x856FA, "Fallout4.esm") as MagicEffect)
				seenPoison = true
			EndIf
			If t.HasMagicEffect(Game.GetFormFromFile(0xDCDFA, "Fallout4.esm") as MagicEffect)
				seenRadiation = true
			EndIf
			If found != ""
				seen += "target " + (i + 1) + ":" + found + "; "
			EndIf
		EndIf
		i += 1
	EndWhile
	If seen != "" && seen != lastSeen
		Say("On targets: " + seen)
	EndIf
	lastSeen = seen
	If targets.Length > 0
		inFight = true
	ElseIf inFight
		inFight = false
		Summary()
	EndIf
	StartTimer(0.5, PollTimer)
EndEvent
