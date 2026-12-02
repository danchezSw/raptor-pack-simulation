# Fact sheet: I Simulated 100 People vs a Pack of Raptors

All outcome numbers come from [raptor_sim.py](raptor_sim.py) (results in `raptor_results.json`).
Run it again with `python raptor_sim.py` (or `python run_parallel.py`, same numbers, faster).

## Published facts used in the script

| Fact | Source |
|---|---|
| Velociraptor weighed roughly 15–20 kg; the quill-knob specimen was ~1.5 m long and ~15 kg | [Science News Explores](https://www.snexplores.org/article/feathered-fossils); Sellers & Manning 2007 used 20 kg |
| Velociraptor had feathers: quill knobs (bumps where large feathers anchored) on the forearm, as in modern birds | Turner, Makovicky & Norell 2007, Science 317:1721; [National Geographic](https://www.nationalgeographic.com/science/article/evidence-that-velociraptor-had-feathers) |
| Deinonychus: ~73–100 kg, ~3 m long (estimates 2.7–4.9 m) | [Deinonychus overview](https://www.wikipedia.org/wiki/Deinonychus) (secondary) |
| Utahraptor: ~5–7 m long; mass estimates ~250–500 kg (2024 estimates ~390–480 kg, one ~780 kg) | [Smithsonian](https://www.smithsonianmag.com/science-nature/utahraptor-largest-raptor-180974954/); [Utahraptor overview](https://wikipedia.com/wiki/Utahraptor) (secondary) |
| A computer model ("evolutionary robotics") gave Velociraptor a top speed of 10.8 m/s (≈ 39 km/h); no estimate exists for Deinonychus | Sellers & Manning 2007, Proc. R. Soc. B 274:2711 ([PMC2279215](https://pmc.ncbi.nlm.nih.gov/articles/PMC2279215)) |
| Several Deinonychus were found with a Tenontosaurus (Ostrom, 1960s): the origin of the pack-hunting idea | Ostrom 1969; Maxwell & Ostrom 1995; summary in [Discover](https://www.discovermagazine.com/the-sciences/do-we-know-if-dinosaurs-were-smart-enough-to-hunt-in-packs) |
| Six parallel, non-overlapping raptor trackways moving the same way (Shandong, China) suggest a group | Li et al. 2008, Naturwissenschaften 95:185 ([ScienceDaily](https://www.sciencedaily.com/releases/2007/10/071028171034.htm)); [National Geographic](https://www.nationalgeographic.com/science/article/at-long-last-dromeosaur-tracks) |
| Utahraptor "megablock": a ~9-ton block of ancient quicksand with an adult and several juveniles and babies; pack or not is debated | [Utah Geological Survey](https://geology.utah.gov/popular/dinosaurs-fossils/megablock); [NPR 2021](https://www.npr.org/2021/03/02/972742593/since-its-discovery-20-years-ago-block-of-fossils-keeps-scientists-busy) |
| Skeptics: Deinonychus probably behaved more like Komodo dragons (gather at prey, little cooperation) | Roach & Brinkman 2007, Bull. Peabody Mus. Nat. Hist. 48:103 ([BioOne](https://bioone.org/journals/bulletin-of-the-peabody-museum-of-natural-history/volume-48/issue-1/0079-032X%282007%2948%5b103%3aAROCPH%5d2.0.CO%3b2/A-Reevaluation-of-Cooperative-Pack-Hunting-and-Gregariousness-in-Deinonychus/10.3374/0079-032X%282007%2948[103:AROCPH]2.0.CO;2.short)) |
| Tooth isotopes: young and adult Deinonychus ate different prey, so the young were probably not fed by adults, which argues against wolf-like packs | Frederickson, Engel & Cifelli 2020, Palaeogeogr. Palaeoclimatol. Palaeoecol. ([UW Oshkosh](https://www.uwosh.edu/today/84696/jurassic-park-got-it-wrong-uwo-research-indicates-raptors-dont-hunt-in-packs/)) |
| Deinonychus could not rotate its forearm: the radius was fixed against the ulna, so its palms faced inward (it could not turn a doorknob, our analogy) | Senter 2006, J. Vertebrate Paleontology 26:897 ([BioOne](https://complete.bioone.org/journals/journal-of-vertebrate-paleontology/volume-26/issue-4/0272-4634(2006)26[897:COFFBD]2.0.CO;2/COMPARISON-OF-FORELIMB-FUNCTION-BETWEEN-DEINONYCHUS-AND-BAMBIRAPTOR-THEROPODA/10.1671/0272-4634(2006)26[897:COFFBD]2.0.CO;2.full)) |
| The enlarged "sickle" claw on the second toe probably worked like an eagle's talon: an anchor to pin prey under the body weight, not a slashing blade (one group's model, based on living birds of prey) | Fowler, Freedman, Scannella & Kambic 2011, PLoS ONE 6:e28964 ([PMC3237572](https://pmc.ncbi.nlm.nih.gov/articles/PMC3237572)); [National Geographic](https://www.nationalgeographic.com/science/article/deinonychus-and-velociraptor-used-their-killing-claws-to-pin-prey-like-eagles-and-hawks) |
| Dilution effect, the T. rex results we compare to | our previous video and its sources |

## Model assumptions (labelled [ASSUME] in the script)

- Deinonychus-sized raptor; top speed 8 / 11 / 14 m/s (29 / 40 / 50 km/h), bracketing the 10.8 m/s Velociraptor model value; 1.0 s acceleration time constant; turns up to 120°/s (tested 60°/s).
- Senses everyone within 300 m, chases the nearest person; a tag is a touch within 1.5 m, then a 3 s pause.
- Packs start together; "mob" = each raptor chases its own nearest person; "team" = never the same person as another raptor.
- The same 100 adults as the T. rex video (same random crowds), YOU 60 m away (24 km/h for 8 s, then ~11 km/h).
- Doors: each person's own door 10–60 m away. Shut door = safe (no forearm rotation, so no doorknob; a lever handle might be different). Open door = the raptor can follow you in.
- Getting away = more than 300 m from every raptor, behind a shut door, or lasting 5 minutes. 400 runs per configuration.

## Honest limits

- Nobody knows Deinonychus's real top speed, stamina or hunting behaviour; we bracket speeds and test both "mob" and "team".
- No terrain, obstacles, or fighting back; it's a game of tag.
- The doorknob point is an inference from forearm anatomy, not an observation.
