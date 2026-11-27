# Demo history
# The seven demo sites and their made-up run history for the seed script: when each run happened, what kind it was, the AI findings of today's pages and the problems that were fixed along the way.

from dataclasses import dataclass, field
from typing import Literal

RunKind = Literal["full", "code", "failed", "ai-stopped", "ai-failed"]


@dataclass(frozen=True)
class Issue:
    page: str
    rule: str
    severity: str
    element: str
    evidence: str
    fix: str
    first: int = 0
    last: int | None = None
    false_alarm: bool = False


@dataclass(frozen=True)
class RunPlan:
    at: str
    kind: RunKind = "full"
    error: str | None = None
    stop_after: int = 0
    failed_pages: dict[str, str] = field(default_factory=dict)
    chats: int = 0


@dataclass(frozen=True)
class SitePlan:
    name: str
    path: str
    added: str
    runs: list[RunPlan]
    review_rate: float = 0.5
    ai_now: list[Issue] = field(default_factory=list)
    fixed: list[Issue] = field(default_factory=list)
    code_first: dict[tuple[str, str], int] = field(default_factory=dict)
    pages_from: dict[str, int] = field(default_factory=dict)


ALT_FIX = 'Add alt text that describes the image, or alt="" if it is only decoration.'
FILENAME_FIX = "Replace the file name with a short description of what the image shows."
SHORT_META_FIX = "Expand it to 50 to 160 characters: say what the page offers."
LONG_META_FIX = "Shorten it to 160 characters or fewer so search results show all of it."
NO_META_FIX = "Add a meta description of 50 to 160 characters that sums up the page."
BROKEN_FIX = "Point the link at a page that exists, or remove it."
VAGUE_FIX = "Use text that says where the link goes, e.g. the name of the page."
EMPTY_LINK_FIX = "Add link text, or an aria-label, that says where the link goes."
ORDER_FIX = "Change it to h3, or add the missing level above it."
H1_FIX = "Keep one h1 for the page's main title and make the others h2."
MISSING_H1_FIX = "Add one h1 that says what the page is about."

LITTLE_SHAPES = SitePlan(
    name="Little Shapes",
    path="/",
    added="2026-10-06T10:05:00",
    review_rate=0.6,
    runs=[
        RunPlan("2026-10-06T10:12:31", chats=1),
        RunPlan("2026-10-13T09:41:07"),
        RunPlan("2026-10-20T14:05:52", kind="ai-stopped", stop_after=3),
        RunPlan("2026-10-20T14:22:18", chats=2),
        RunPlan("2026-10-28T11:30:44", kind="code"),
        RunPlan("2026-11-04T10:02:13", chats=1),
        RunPlan("2026-11-17T15:47:39"),
    ],
    ai_now=[
        Issue(
            "shop.html",
            "alt-mismatch",
            "high",
            "img green-triangle.png",
            'The alt text says "Yellow wooden star", but the image shows a green triangle on a cream background.',
            'Replace the alt text with: "Green wooden triangle on a cream background."',
        ),
        Issue(
            "faq.html",
            "unclear-heading",
            "low",
            'h1 "Stuff"',
            'The heading "Stuff" names no topic. The questions under it cover cleaning wooden toys, paint safety and replacement parts.',
            'Replace the heading with "Caring for your toys" so readers can see what the section covers.',
        ),
        Issue(
            "news.html",
            "off-brand-tone",
            "medium",
            "autumn range paragraph",
            "\"BUY NOW!!! Our autumn shapes are FLYING off the shelves and stock WON'T last. Don't be the only parent whose kid is stuck with boring plastic junk.\" uses capitals, fake urgency and an insult.",
            'Replace with: "Our autumn range is here: a crescent, a hexagon and a chunky arch, made in small batches."',
        ),
        Issue(
            "news.html",
            "weak-meta-description",
            "low",
            "meta description",
            '"Read the latest news and updates from our company about various things." The right length, but it never says what the news is about.',
            'Replace with: "New wooden toys, workshop stories and seasonal sales from Little Shapes, the family toy maker."',
        ),
    ],
    fixed=[
        Issue(
            "index.html",
            "alt-mismatch",
            "high",
            "img red-circle.png",
            'The alt text says "A red wooden circle on a cream background", but the image is a flat red disc with no visible wood grain.',
            'Replace the alt text with: "Flat red circle on a cream background."',
            last=3,
            false_alarm=True,
        ),
        Issue(
            "shop.html",
            "alt-mismatch",
            "high",
            "img red-circle.png",
            'The alt text says "Red wooden circle", but the picture shows a plain red circle, not a wooden one.',
            'Replace the alt text with: "Red circle shape."',
            last=3,
            false_alarm=True,
        ),
        Issue(
            "delivery.html",
            "broken-link",
            "high",
            "a to /returns-policy.html",
            "Returns 404 Not Found",
            BROKEN_FIX,
            last=0,
        ),
        Issue(
            "delivery.html",
            "meta-too-long",
            "low",
            "meta description",
            '174 characters (maximum 160): "Free UK delivery on orders over £40, next-day delivery befor…"',
            LONG_META_FIX,
            last=1,
        ),
        Issue(
            "index.html",
            "meta-too-short",
            "low",
            "meta description",
            '"Wooden toys." is 12 characters (minimum 50)',
            SHORT_META_FIX,
            last=2,
        ),
        Issue(
            "contact.html",
            "empty-link-text",
            "high",
            "a to tel:01632960777",
            "Link has no text, aria-label or image alt",
            EMPTY_LINK_FIX,
            last=2,
        ),
        Issue(
            "about.html",
            "alt-is-filename",
            "medium",
            "img workshop.jpg",
            'Alt is "workshop.jpg"',
            FILENAME_FIX,
            last=3,
        ),
        Issue(
            "shop.html",
            "heading-order",
            "medium",
            'h4 "Stacking sets"',
            "h2 is followed directly by h4, skipping h3",
            ORDER_FIX,
            last=3,
        ),
        Issue(
            "shop.html",
            "vague-link-text",
            "low",
            "a to /delivery.html",
            'Link text is "more"',
            VAGUE_FIX,
            last=4,
        ),
        Issue(
            "index.html",
            "unclear-heading",
            "low",
            'h2 "Things"',
            'The heading "Things" names no topic. The cards under it are the three best-selling toys of the month.',
            'Replace the heading with "Our best sellers this month".',
            last=4,
        ),
        Issue(
            "news.html",
            "off-brand-tone",
            "medium",
            "second news item",
            "\"Hurry!!! Once they're gone they're GONE.\" uses capitals and fake urgency, which the brand guide rules out.",
            'Replace with: "We make a small batch each season, so some colours sell out."',
            last=4,
        ),
        Issue(
            "about.html",
            "weak-meta-description",
            "low",
            "meta description",
            '"About Little Shapes and our story and what we do and more." It never says the company makes wooden toys.',
            'Replace with: "Little Shapes is a family workshop making simple wooden toys from beech, finished with water-based paint."',
            last=4,
        ),
        Issue(
            "faq.html",
            "missing-alt",
            "high",
            "img paint-pots.png",
            "No alt attribute",
            ALT_FIX,
            last=5,
        ),
    ],
)

STILLWATER = SitePlan(
    name="Stillwater Dental",
    path="/stillwater/",
    added="2026-10-08T11:12:00",
    review_rate=0.55,
    runs=[
        RunPlan("2026-10-08T11:20:05"),
        RunPlan("2026-10-15T09:55:41", chats=1),
        RunPlan(
            "2026-10-22T16:10:12",
            kind="failed",
            error="Could not download http://localhost:8080/stillwater/sitemap.xml: All connection attempts failed",
        ),
        RunPlan("2026-10-22T16:31:58"),
        RunPlan("2026-11-05T10:44:20", chats=1),
        RunPlan("2026-11-19T13:12:09"),
    ],
    ai_now=[
        Issue(
            "",
            "off-brand-tone",
            "high",
            "Nervous patients section body",
            '"Scared of the dentist? Honestly, it\'s time to get over it!!! Stop making excuses and BOOK NOW before our slots are GONE."',
            'Replace with: "Feeling nervous about the dentist is very common, and we go at your pace. You can book a visit whenever you feel ready."',
        ),
        Issue(
            "",
            "off-brand-tone",
            "medium",
            "Nervous patients section body",
            '"it\'s time to get over it!!!" uses three exclamation marks, and the page has more than one in total.',
            "Remove the exclamation marks and the scolding line.",
        ),
        Issue(
            "treatments.html",
            "unclear-heading",
            "low",
            'h3 "Emergency appointments"',
            'The heading "Emergency appointments" is followed by "If you are in pain, call us and we will find the earliest suitable appointment."',
            'No change strictly needed. Optional: "Urgent appointments if you are in pain".',
            false_alarm=True,
        ),
        Issue(
            "nervous-patients.html",
            "unclear-heading",
            "low",
            'h2 "Other bits"',
            'The heading "Other bits" names no topic. Its section lists free parking, step-free access, a ground-floor treatment room and the option to bring a friend.',
            'Replace with: "Practical things to know before you come"',
        ),
        Issue(
            "prices.html",
            "weak-meta-description",
            "low",
            "meta description",
            '"Prices and information about our services and other things."',
            'Replace with: "See our fees for check-ups, hygiene visits, X-rays, whitening and clear aligners, with payment plans on treatments over £500."',
        ),
        Issue(
            "team.html",
            "alt-mismatch",
            "high",
            "img treatment-room.png",
            'alt="Dr Okafor smiling at reception"; the image shows an empty treatment room: a dark green chair, a wall-mounted lamp arm, a window and a plant.',
            'Replace alt text with: "Empty dental treatment room with a green chair, a wall lamp, a window and a potted plant."',
        ),
    ],
    fixed=[
        Issue(
            "prices.html",
            "missing-meta-description",
            "medium",
            "meta description",
            "No meta description",
            NO_META_FIX,
            last=0,
        ),
        Issue(
            "team.html",
            "missing-alt",
            "high",
            "img dr-okafor.png",
            "No alt attribute",
            ALT_FIX,
            last=1,
        ),
        Issue(
            "team.html",
            "missing-alt",
            "high",
            "img dr-patel.png",
            "No alt attribute",
            ALT_FIX,
            last=1,
        ),
        Issue(
            "contact.html",
            "broken-link",
            "high",
            "a to /stillwater/parking.html",
            "Returns 404 Not Found",
            BROKEN_FIX,
            last=3,
        ),
        Issue(
            "prices.html",
            "off-brand-tone",
            "medium",
            "payment plans paragraph",
            '"LIMITED TIME: 0% finance ends soon, don\'t miss out!" uses capitals and pressure to book, which the brand guide forbids.',
            'Replace with: "You can spread the cost of treatments over £500 with an interest-free payment plan."',
            last=3,
        ),
        Issue(
            "nervous-patients.html",
            "multiple-h1",
            "medium",
            'h1 "You are not alone"',
            "Page has 2 h1 headings",
            H1_FIX,
            last=4,
        ),
        Issue(
            "treatments.html",
            "vague-link-text",
            "low",
            "a to /stillwater/prices.html",
            'Link text is "click here"',
            VAGUE_FIX,
            last=4,
        ),
    ],
)

WILDFELL = SitePlan(
    name="Wildfell",
    path="/wildfell/",
    added="2026-10-14T10:21:00",
    review_rate=0.5,
    runs=[
        RunPlan("2026-10-14T10:30:16"),
        RunPlan("2026-10-21T11:05:33", chats=1),
        RunPlan("2026-10-29T09:15:02"),
        RunPlan("2026-11-06T14:40:27", kind="code"),
        RunPlan("2026-11-12T10:20:49", chats=1),
        RunPlan("2026-11-21T08:52:10", kind="ai-failed", stop_after=2),
        RunPlan("2026-11-21T09:08:25"),
    ],
    pages_from={"trips/cairngorms.html": 2, "trips/helvellyn.html": 2},
    ai_now=[
        Issue(
            "index.html",
            "unclear-heading",
            "low",
            'h2 "More"',
            'The heading "More" names no topic. The two cards under it cover a winter wild camp kit list and reading a mountain forecast.',
            'Replace the heading with "Winter kit and forecasts" so readers can see what the section covers.',
        ),
        Issue(
            "journal.html",
            "off-brand-tone",
            "high",
            "journal intro line",
            '"Only real adventurers need apply. Couch potatoes, stay home." gatekeeps and mocks readers.',
            'Replace with: "Every grade has a trip for you. Start with grade 1 and build up."',
        ),
        Issue(
            "about.html",
            "weak-meta-description",
            "low",
            "meta description",
            '"About us and what we do and other information about Wildfell." It says the page is about Wildfell but never says what the company offers.',
            'Replace with: "Guided winter walks, scrambles and skills courses in the Lake District and Scottish Highlands, in small groups."',
        ),
        Issue(
            "trips/cairngorms.html",
            "unclear-heading",
            "low",
            'h2 "The day"',
            'Heading "The day" sits above a three-day itinerary and names no topic.',
            'Replace with "Day by day: what you will do".',
            first=2,
        ),
        Issue(
            "index.html",
            "alt-mismatch",
            "high",
            "img hero-ridge-dusk.png",
            'The alt text says "Kayakers on a calm lake", but the image shows snow-capped mountain ridges under a dusk sky.',
            'Replace the alt text with: "Layered, snow-capped mountain ridges under a dusk sky."',
        ),
    ],
    fixed=[
        Issue(
            "skills.html",
            "missing-meta-description",
            "medium",
            "meta description",
            "No meta description",
            NO_META_FIX,
            last=0,
        ),
        Issue(
            "about.html",
            "alt-is-filename",
            "medium",
            "img guides-on-summit.png",
            'Alt is "guides_final_v2.png"',
            FILENAME_FIX,
            last=0,
        ),
        Issue(
            "trips.html",
            "vague-link-text",
            "low",
            "a to /wildfell/trips/cairngorms.html",
            'Link text is "details"',
            VAGUE_FIX,
            last=1,
        ),
        Issue(
            "kit-list.html",
            "off-brand-tone",
            "medium",
            "kit list intro",
            '"Turn up in jeans and you\'re going home. No excuses." scolds readers instead of guiding them.',
            'Replace with: "Jeans get cold and heavy when wet, so wear walking trousers. We can lend you a pair."',
            last=1,
        ),
        Issue(
            "trips/helvellyn.html",
            "missing-alt",
            "high",
            "img striding-edge.png",
            "No alt attribute",
            ALT_FIX,
            first=2,
            last=3,
        ),
        Issue(
            "trips/helvellyn.html",
            "meta-too-short",
            "low",
            "meta description",
            '"Helvellyn." is 10 characters (minimum 50)',
            SHORT_META_FIX,
            first=2,
            last=3,
        ),
        Issue(
            "trips/cairngorms.html",
            "broken-link",
            "high",
            "a to /wildfell/book.html",
            "Returns 404 Not Found",
            BROKEN_FIX,
            first=2,
            last=3,
        ),
        Issue(
            "trips/cairngorms.html",
            "heading-order",
            "medium",
            'h4 "What to bring"',
            "h2 is followed directly by h4, skipping h3",
            ORDER_FIX,
            first=2,
            last=4,
        ),
        Issue(
            "trips/helvellyn.html",
            "unclear-heading",
            "low",
            'h2 "Info"',
            'The heading "Info" names no topic. The section lists the grade, group size and meeting point.',
            'Replace with "Grade, group size and meeting point".',
            first=2,
            last=2,
        ),
    ],
)

PELL = SitePlan(
    name="Pell & Sons Plumbing",
    path="/pell-and-sons/",
    added="2026-10-20T14:48:00",
    review_rate=0.0,
    runs=[
        RunPlan("2026-10-20T15:02:40"),
        RunPlan("2026-11-03T10:18:11"),
        RunPlan(
            "2026-11-13T08:55:03",
            kind="failed",
            error="http://localhost:8080/pell-and-sons/sitemap.xml answered with HTTP 503",
        ),
        RunPlan("2026-11-13T09:30:57", failed_pages={"contact.html": "HTTP 500"}),
        RunPlan("2026-11-20T11:00:26", chats=1),
    ],
    code_first={("reviews.html", "broken-link"): 1},
    ai_now=[
        Issue(
            "",
            "off-brand-tone",
            "high",
            "hero paragraph",
            "\"CHEAPEST IN TOWN!!! Don't get ripped off by the cowboys down the road, call the REAL professionals before it's TOO LATE!!!\" shouts, attacks competitors and invents urgency.",
            'Replace with: "Fixed prices agreed before we start, from a family firm that has been fixing local homes since 1987."',
        ),
        Issue(
            "boilers.html",
            "off-brand-tone",
            "high",
            "boiler warning paragraph",
            '"Your old boiler is a DEATH TRAP. Every day you wait you are putting your family at risk!!!" uses fear and capitals to push a sale.',
            'Replace with: "An older boiler can cost more to run. We can check yours and tell you honestly whether it is worth replacing."',
        ),
        Issue(
            "emergency.html",
            "off-brand-tone",
            "medium",
            "emergency banner",
            '"WATER EVERYWHERE? CALL NOW!!! Every minute costs you HUNDREDS!!!" is all capitals with six exclamation marks.',
            'Replace with: "Water leaking? Turn off the stopcock, then call us any time on 01632 960499."',
        ),
        Issue(
            "services.html",
            "unclear-heading",
            "low",
            'h2 "Misc"',
            'The heading "Misc" names no topic. The section lists outside taps, appliance hook-ups, radiator moves and power flushing.',
            'Replace with "Smaller jobs around the house".',
        ),
        Issue(
            "reviews.html",
            "unclear-heading",
            "low",
            'h2 "Stuff people said"',
            '"Stuff people said" reads as careless for a reviews section and doesn\'t say these are customer reviews.',
            'Replace with "What our customers say".',
        ),
        Issue(
            "about.html",
            "alt-mismatch",
            "high",
            "img team.png",
            'The alt text says "Our new showroom on the high street", but the image shows three people standing side by side in work shirts.',
            'Replace the alt text with: "Three Pell & Sons engineers standing together in blue and orange work shirts."',
        ),
        Issue(
            "about.html",
            "weak-meta-description",
            "low",
            "meta description",
            '"About Pell and Sons and what we do and other information about the company." It never mentions plumbing, heating or the area served.',
            'Replace with: "Family plumbing and heating firm since 1987: Gas Safe engineers, fixed prices and a 24 hour emergency line."',
        ),
    ],
    fixed=[
        Issue(
            "",
            "meta-too-short",
            "low",
            "meta description",
            '"Plumbers." is 9 characters (minimum 50)',
            SHORT_META_FIX,
            last=0,
        ),
        Issue(
            "contact.html",
            "broken-link",
            "high",
            "a to /pell-and-sons/map.html",
            "Returns 404 Not Found",
            BROKEN_FIX,
            last=1,
        ),
        Issue(
            "services.html",
            "alt-mismatch",
            "high",
            "img bathroom.png",
            'The alt text says "Before and after kitchen", but the image shows a white bathroom with a bath, toilet and basin.',
            'Replace the alt text with: "Fitted white bathroom with a bath, toilet and basin."',
            first=1,
            last=1,
        ),
    ],
)

OAKMERE = SitePlan(
    name="Oakmere Library",
    path="/oakmere/",
    added="2026-10-22T12:51:00",
    review_rate=0.9,
    runs=[
        RunPlan(
            "2026-10-22T12:55:10",
            kind="failed",
            error="http://localhost:8080/oakmere/sitemap.xml answered with HTTP 404",
        ),
        RunPlan("2026-10-22T13:00:47", chats=1),
        RunPlan("2026-10-29T13:10:05"),
        RunPlan("2026-11-05T13:05:36", kind="code"),
        RunPlan("2026-11-12T13:00:14"),
        RunPlan("2026-11-19T13:02:51"),
    ],
    fixed=[
        Issue(
            "", "missing-alt", "high", "img reading-room.png", "No alt attribute", ALT_FIX, last=1
        ),
        Issue(
            "borrow.html",
            "meta-too-long",
            "low",
            "meta description",
            '183 characters (maximum 160): "How to join Oakmere Library for free, how many books you can…"',
            LONG_META_FIX,
            last=1,
        ),
        Issue(
            "events.html",
            "unclear-heading",
            "low",
            'h2 "Other"',
            'The heading "Other" names no topic. The section covers the knitting circle and the monthly author talk.',
            'Replace with "Knitting circle and author talks".',
            last=1,
        ),
        Issue(
            "children.html",
            "alt-is-filename",
            "medium",
            "img story-time.png",
            'Alt is "story-time.png"',
            FILENAME_FIX,
            last=2,
        ),
        Issue(
            "visit.html",
            "broken-link",
            "high",
            "a to /oakmere/parking.html",
            "Returns 404 Not Found",
            BROKEN_FIX,
            last=2,
        ),
        Issue(
            "children.html",
            "off-brand-tone",
            "low",
            "homework help paragraph",
            '"No phones, no noise, no exceptions." is curt where the brand guide asks for a warm, welcoming voice.',
            'Replace with: "Please keep phones on silent so everyone can concentrate."',
            last=2,
        ),
        Issue(
            "index.html",
            "alt-mismatch",
            "high",
            "img reading-room.png",
            'The alt text says "Children at story time", but the image shows bookcases in the reading room.',
            'Replace the alt text with: "The reading room: three tall wooden bookcases full of colourful books."',
            first=2,
            last=4,
        ),
        Issue(
            "visit.html",
            "heading-order",
            "medium",
            'h4 "Bus routes"',
            "h2 is followed directly by h4, skipping h3",
            ORDER_FIX,
            last=3,
        ),
    ],
)

KESTREL = SitePlan(
    name="Kestrel Cycles",
    path="/kestrel/",
    added="2026-10-27T09:40:00",
    review_rate=0.7,
    runs=[
        RunPlan("2026-10-27T09:46:12", chats=1),
        RunPlan("2026-11-03T09:52:40"),
        RunPlan("2026-11-10T09:48:05", kind="code"),
        RunPlan("2026-11-17T09:44:31", chats=1),
        RunPlan("2026-11-24T09:41:58"),
    ],
    ai_now=[
        Issue(
            "servicing.html",
            "off-brand-tone",
            "high",
            "servicing intro paragraph",
            "\"Seriously, if you haven't serviced your bike this year you're riding a death trap. Book in NOW before the spring rush, or don't come crying to us.\" scolds readers, uses fear and capitals.",
            'Replace with: "A yearly service keeps your bike safe and running smoothly. Spring gets busy, so it\'s worth booking early."',
        ),
        Issue(
            "servicing.html",
            "alt-mismatch",
            "high",
            "img workshop.png",
            'The alt text says "A mechanic adjusting brakes on a mountain bike", but the image shows an empty workshop with a bench, a wheel and tools on the wall. There is no person.',
            'Replace the alt text with: "The Kestrel workshop: a work bench, a bike wheel and tools hanging on the wall."',
        ),
        Issue(
            "servicing.html",
            "unclear-heading",
            "low",
            'h2 "Bits and bobs"',
            'The heading "Bits and bobs" names no topic. The section lists wheel builds, bearings, tubeless set-up and bike fitting.',
            'Replace with "Other workshop jobs".',
        ),
    ],
    fixed=[
        Issue("", "missing-alt", "high", "img road-bike.png", "No alt attribute", ALT_FIX, last=0),
        Issue(
            "rides.html",
            "meta-too-long",
            "low",
            "meta description",
            '171 characters (maximum 160): "Free Saturday group rides from Kestrel Cycles, with a socia…"',
            LONG_META_FIX,
            last=0,
        ),
        Issue(
            "rides.html",
            "off-brand-tone",
            "medium",
            "faster ride paragraph",
            "\"Can't hold 25 km/h? Don't bother turning up.\" shuts people out of a ride the page calls no-drop.",
            'Replace with: "About 70 km with a few climbs. If you\'re new, try the social ride first."',
            last=1,
        ),
        Issue(
            "contact.html",
            "empty-link-text",
            "high",
            "a to https://www.instagram.com/",
            "Link has no text, aria-label or image alt",
            EMPTY_LINK_FIX,
            last=2,
        ),
        Issue(
            "bikes.html",
            "alt-is-filename",
            "medium",
            "img gravel-bike.png",
            'Alt is "gravel_bike_FINAL.png"',
            FILENAME_FIX,
            last=3,
        ),
    ],
)

FERNHILL = SitePlan(
    name="Fernhill Bakery",
    path="/fernhill/",
    added="2026-11-10T16:14:00",
    review_rate=0.4,
    runs=[
        RunPlan(
            "2026-11-10T16:20:09",
            kind="failed",
            error="http://localhost:8080/fernhill/sitemap.xml answered with HTTP 404",
        ),
        RunPlan("2026-11-10T16:34:45", chats=1),
        RunPlan("2026-11-17T10:15:30"),
        RunPlan("2026-11-23T10:40:02"),
    ],
    ai_now=[
        Issue(
            "cakes.html",
            "unclear-heading",
            "low",
            'h2 "Always on"',
            'The h2 "Always on" introduces "Lemon drizzle and carrot and walnut, by the slice or whole." The heading names no cakes or topic.',
            'Replace the h2 with: "Cakes we bake every week"',
        ),
    ],
    fixed=[
        Issue(
            "",
            "meta-too-short",
            "low",
            "meta description",
            '"Bakery." is 7 characters (minimum 50)',
            SHORT_META_FIX,
            last=1,
        ),
        Issue(
            "visit.html",
            "missing-h1",
            "medium",
            "page",
            "Headings start at h2",
            MISSING_H1_FIX,
            last=2,
        ),
        Issue(
            "cakes.html",
            "off-brand-tone",
            "medium",
            "special orders paragraph",
            "\"Order 48 hours ahead. We WON'T do last-minute cakes, so don't ask.\" sounds cold and uses capitals for emphasis.",
            'Replace with: "Please order 48 hours ahead so we can bake your cake fresh."',
            last=2,
        ),
        Issue(
            "breads.html",
            "vague-link-text",
            "low",
            "a to /fernhill/visit.html",
            'Link text is "here"',
            VAGUE_FIX,
            last=1,
        ),
    ],
)

SITES = [LITTLE_SHAPES, STILLWATER, WILDFELL, PELL, OAKMERE, KESTREL, FERNHILL]
