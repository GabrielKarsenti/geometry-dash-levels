"""Editorial content shared by the interactive review and the short print edition."""

import json
from dataclasses import dataclass
from pathlib import Path

OUT = Path("../../outputs/Tideglass").resolve()
OUT.mkdir(parents=True, exist_ok=True)
MEDIA = Path("delivery/frames")
DATA = json.loads(Path("checks/TideglassFINAL-audit.json").read_text())
LOG = json.loads(Path("checks/release-receipt.json").read_text())
TIMELINE = json.loads(Path("delivery/timeline.json").read_text())
RATING = "https://www.robtopgames.com/files/GDRating.pdf"
ADVISORS = "https://www.robtopgames.com/faq/en/answers/moderator/"
MUSIC = "https://www.robtopgames.com/faq/en/answers/music/"
AURA = "https://www.newgrounds.com/audio/listen/844658"
BOOK = "https://www.robtopgames.com/files/GDEditor.pdf"


def stamp(t):
    minutes = int(t // 60)
    return f"{minutes}:{t - minutes * 60:05.2f}"


@dataclass(frozen=True)
class Review:
    then: tuple
    now: tuple
    title: str
    next: str
    original: str
    revision: str
    risk: str
    anchor: int
    ref: str
    scene: str

    @property
    def video(self):
        return (
            "https://www.youtube.com/watch?v="
            + ("Ei1EP8KFyPw" if self.ref == "Elemental III" else "pxrsz8zY4s8")
            + f"&t={self.anchor}s"
        )


NOTES = [
    Review(
        (4, 3, 5, 4),
        (4, 4, 5, 5),
        "A brass seal gives way to the shore",
        "Read the gold diamond at the lip of the first step. The black orb cuts the robot jump short.",
        "The opening wash competed with the lettering. A plain jump into the first pad left the second half of the intro feeling empty.",
        "I reduced the opening glare and timed the seal to part before the first jump. A pink rebound hands off to a downward spider orb and a short pad catch beneath the lighthouse.",
        "The UFO takeoff and the pad after the purple dive need a real run. The new rebound is brief.",
        23,
        "Elemental III",
        "Yoshme isolates pale platforms against violet. Our bright lip reads over the sunrise. The bell and lighthouse crowd the first rebound more than the reference does.",
    ),
    Review(
        (4, 3, 4, 4),
        (5, 4, 5, 5),
        "The two lanes open each other",
        "The lower ball sets the rhythm. Above it, the spider gives way to an inverted cube and then a robot. Shorten the first robot hold.",
        "The top lane copied the pulse of the lower one too closely. Identical rails made the handoffs hard to read and the two paths worked independently.",
        "The mill sails pick up a second melodic line. The divider changes height, and five switches retract bolts in the partner’s lane. An angled dash, ceiling transfer and two unequal robot holds break the rhythm.",
        "Watch the rise into the upper spider and the reunion before the ship. A missed switch should leave a bolt in the other lane.",
        47,
        "Savage decay",
        "Xukarns uses dark bone forms to separate ball and machinery. The cutaway brass bridge gives a clearer split. The skyline is busier under the lower ball.",
    ),
    Review(
        (4, 3, 5, 4),
        (4, 4, 5, 4),
        "Fly through a moving airship yard",
        "Start low, steer up the piston steps, then make three UFO flaps. A short wave and a blue ceiling transfer carry you into the lock.",
        "The calibrated flight grazed a piston. Another opening left little room for the observed UFO path. Bright frame braces drew attention away from the ship.",
        "I reshaped the lower and upper lips from the recorded routes, relieved the last ship gate and separated the hanging bell. A blue orb sends the cube to a new ceiling before a purple plunge.",
        "This is the least forgiving steering passage. The airship can line up behind your icon. Check the exit at about 22 seconds.",
        23,
        "Savage decay",
        "The reference’s single bright pivot is a stronger focal point. The airship silhouette reads well at a distance, but the columns repeat more often.",
    ),
    Review(
        (4, 3, 4, 4),
        (4, 5, 4, 5),
        "Memorize the first bell pattern",
        "Read the row above the spider. In the ball section, tap for a ring and coast for a cross. A filled slot confirms an answer.",
        "The first memory strip disappeared with little feedback. Moving teleport targets were a risk for early or late inputs. The shafts looked too similar after the first climb.",
        "Fixed targets preserve horizontal position. The five decisions change floors under a traveling pointer. Each correct contact lights a chord and pulls a shutter while the tide rises.",
        "Check the timing between the preview fading and the first orb appearing. The shutter must be fully open at ball contact.",
        50,
        "Elemental III",
        "A rapid gravity and dive chain fits in one compact pocket. Our lit strip gives more advance information, with less variation in surface texture across the three floors.",
    ),
    Review(
        (3, 4, 5, 5),
        (4, 4, 5, 5),
        "The tide reveals a sleeping clock",
        "A miniature cube, two gravity dives and a held green dash cross the quieter phrase. Release into the dark orb before the whale opens its eye.",
        "The medusae and whale had enough depth, but the soft music lost its visual response when the main percussion dropped out.",
        "Eight separate accents now follow changes in the quieter instruments. Light travels through the bells, the whale’s flukes turn and its eye opens ahead of the bass return.",
        "The broad onset detector is weakest here. Listen for the soft notes and decide whether the bell flashes feel early. Check both sizes at the first pink orb.",
        59,
        "Savage decay",
        "Its waterfall uses more natural material changes. The articulated whale and illuminated jellyfish tell a clearer story here, especially in motion.",
    ),
    Review(
        (4, 2, 5, 4),
        (5, 4, 5, 5),
        "Touch both edges of the clock",
        "At the split, skim opposite brass rails to open each pair of shutters. Follow gold for presses and cyan for releases when the lower wave becomes a cube.",
        "The top wave left the projected frame at the exit. The first crossover accepted one long hold. The mixed pair gave little feedback about which end of a hold was wrong.",
        "I delayed the zoom, changed the center tooth into a double turn and added six pairs of responsive lights. A short spider-orb dive changes both the cube path and the upper wave.",
        "Watch the upper rail with the progress bar enabled. Three paired switches, the crossing at 49.6 seconds and the last transfer need a native check.",
        82,
        "Elemental III",
        "Yoshme’s pointed passage has a clean silhouette and discreet diamonds. Our dual makes the boundary itself a switch. The additional eye and two trails cost some visual quiet.",
    ),
    Review(
        (4, 3, 4, 4),
        (5, 4, 5, 5),
        "Thread the inverted gardens",
        "Invert on green, recover on blue, then alternate four flaps and four swing changes before banking into the small wave.",
        "A diagonal brace covered a decision. The swing had broad, similar openings, so the visual climax arrived with little change in control.",
        "I moved the brace, narrowed the swing to five shaped banks, added blooming tips and linked a turning lotus to the musical accents. A size change makes the final wave turn twice as steep.",
        "Approach height and velocity matter most at the swing. Treat its four timings as a guide. Check the mini-wave exit before the light change.",
        71,
        "Elemental III",
        "The suspended amber channel gives its dash more open sky. Our glass columns and lotus carry the climb well, with a tighter handoff to the mini wave.",
    ),
    Review(
        (4, 3, 4, 3),
        (4, 4, 5, 5),
        "Bring the lighthouse back to life",
        "Dash alongside the tram, dive to the second code and read the six notes below the track. The last pad lands on a moving skiff.",
        "The final black orb could be bypassed, the returning light washed out the screen and the ending left the icon running on a plain pier.",
        "I changed the dash stop and bell, added a quicker second code, then built a moving boat with a drive wheel and mast. The lighthouse beam sweeps through the opening seal as it turns into a sun.",
        "Look down for the second code. Check the transition out of the last teleport, the landing on the skiff and the time the game takes to finish.",
        83,
        "Savage decay",
        "The flags and rough ridge give the reference more organic surface detail. Our return to the same lighthouse and the moving skiff give the ending a stronger visual callback.",
    ),
]
assert len(NOTES) == len(DATA["music"]["sections"]) == 8
RUBRIC = [
    (
        "Play and fairness",
        "Traverse the section in the game. Read the next decision, test both timing extremes and recover at each handoff.",
        "A memorable, varied movement that allows alternate timing without forced spam.",
    ),
    (
        "Music",
        "Give each section a phrase cue and at least two accents. Keep primary cues within 80 ms of the intended beat or subdivision.",
        "A second instrumental layer drives distinct animation or inputs.",
    ),
    (
        "Readability",
        "Separate icon, edge, orb and threat at play size during a cut and a busy passage.",
        "Show how to act before a gravity change, portal or new mechanic.",
    ),
    (
        "Drawing and identity",
        "Use at least three planes, finished surfaces, scene-specific light or air detail and a recognizable motif.",
        "A custom focal silhouette advances the story.",
    ),
    (
        "Motion and continuity",
        "Time two independent forms of motion or light. Keep transitions motivated and the path visible.",
        "An articulated reveal or camera move changes composition with the song.",
    ),
    (
        "Finish and performance",
        "Compare an in-game frame to a named peer. Confirm smooth play in a busy scene and essential cues in low detail.",
        "Outstanding economy or polish backed by a smooth native run.",
    ),
]
TODO = [
    (
        "Find Tideglass",
        "Open Create and look for Tideglass first in My Levels. Use the installed copy. Keep the GMD file as a spare to avoid creating a duplicate.",
    ),
    (
        "Check the sound",
        "Use Creo’s Aura, song 844658. Start from zero and listen for the first surge at 7.50 s, the quiet break at 37.50 s, the wave at 45.00 s and the release at 75.00 s.",
    ),
    (
        "Practice the handoffs",
        "Test the two-player split on one control, ship into UFO, both memory rooms, the outer wave rails, swing entry and the skiff landing. Check for blind deaths or routes around a required input.",
    ),
    (
        "Check performance",
        "Compare normal and low detail, especially at the locks and the whale. Watch the top icon with your usual progress display. Fix any stall, clipping or failed mechanism before verifying.",
    ),
    (
        "Verify yourself",
        "Beat the entire level from zero in normal mode without gameplay assists or a Start Position. Verify again after gameplay edits. The old progress counter belongs to an earlier draft.",
    ),
    (
        "Share when satisfied",
        "Credit Creo and choose 10 stars if you want to request Demon. Save the published level ID. The community votes on the Demon subclass after a Demon rating.",
    ),
    (
        "Request a send",
        "Choose a Rating Advisor or Moderator with an open public request queue. Follow its rules and include the ID, title, intended difficulty and a short clear recording if requested. A send carries no guarantee.",
    ),
]
