"""Author the booking evaluation package from the published generic source."""

import copy
import hashlib
import json
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
BASE = "d72d6f07766a6d5afdfed54a8b7ed08ccd4d81eba1541d0d39a4bd256d0ef978"
ARCHIVE = WORKSPACE / ".omo/foundation-release-20261203/published-store/objects" / f"{BASE}.tar"
NAME = "pkg:clod/com.clodhub/booking-recipe"
OLD = "pkg:clod/com.clodhub/webshop-recipe"


def write_json(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, separators=(",", ":"), ensure_ascii=False) if path == "component.json" else json.dumps(value, indent=2, ensure_ascii=False)
    target.write_text(text + "\n")


with tarfile.open(ARCHIVE) as archive:
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != BASE:
        raise ValueError("Source archive differs")
    for member in archive.getmembers():
        relative = Path(member.name)
        if not member.isfile() or relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unexpected source archive member: {member.name}")
        if member.name.startswith("examples/answers/"):
            continue
        target = ROOT / relative
        data = archive.extractfile(member).read()
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError(f"Existing output differs: {target}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(member.mode)

manifest = json.loads((ROOT / "component.json").read_text())
recipe = json.loads((ROOT / "recipe.json").read_text())
manifest["identity"].update(name=NAME, version="0.1.0", sourceRevision="e9701f79756712d9f934923f66f7efc6b2e0a2ab",
                            sourceTreeDigest="0" * 64)
manifest["facilities"] = [{"id": "application", "description": "Appointment pages, service choices, cancellation links and calendar feeds for a sample booking application"}]
manifest["maintenance"] = {
    "owners": ["Level N Ltd"],
    "repository": "https://github.com/clodhub/booking-recipe",
    "contact": "https://github.com/clodhub/booking-recipe/issues",
    "updates": {"source": "https://github.com/clodhub/booking-recipe/releases", "strategy": "manual"},
}
manifest["release"] = {"channel": "features", "fixes": []}
manifest["format"] = 5
manifest["mutableDirectories"] = [
    {"destination": ".next", "purpose": "build"},
    {"destination": "node_modules", "purpose": "build"},
    {"destination": "src/generated", "purpose": "build"},
    {"destination": "data", "purpose": "runtime"},
]
for setting in manifest["collect"]:
    if setting["id"] in ("giftCards", "promotions", "memberPricing", "homeVisits", "live"):
        setting["default"] = False

recipe.update(name=NAME, version="0.1.0", title="Appointment Booking",
              summary="An appointment-booking evaluation example with sample services, available times, cancellation links and a calendar feed. No payment account is needed for the default example.",
              tags=["appointments", "booking", "calendar", "example"])
constants = {"booking": "true", "giftCards": "false", "promotions": "false",
             "memberPricing": "false", "homeVisits": "false", "live": "false"}
removed = set(constants) | {"homeVisitRadiusKm", "homeVisitFee", "position", "paymentKey",
                            "paymentWebhookSecret", "mailKey", "adminPin", "staffPin", "signingSecret"}
recipe["questions"] = [q for q in recipe["questions"] if q["id"] not in removed]
for question in recipe["questions"]:
    if question["id"] == "shopName":
        question["question"] = "What is the appointment service called?"
    if question["id"] == "depositPercent":
        question["default"] = 0
    if isinstance(question.get("askWhen"), str):
        for name, literal in constants.items():
            question["askWhen"] = re.sub(rf"\b{name}\b", literal, question["askWhen"])
for component in recipe["components"]:
    if isinstance(component.get("includedWhen"), str):
        for name, literal in constants.items():
            component["includedWhen"] = re.sub(rf"\b{name}\b", literal, component["includedWhen"])
    if component["id"] == "records":
        component["configuration"]["database"] = "appointments"
    if component["id"] == "payments":
        component["includedWhen"] = "depositPercent > 0"
answers = {key: value for key, value in recipe["tests"]["defaultAnswers"].items() if key not in removed}
answers.update(shopName="Example Appointments", depositPercent=0, hosting="own-hardware",
               database="memory", calendar="shop", siteAddress="http://localhost:3000")
recipe["tests"] = {"defaultAnswers": answers, "answerSets": [{"id": "sample-appointments", "answers": answers}]}
write_json("examples/answers/sample-appointments.json", answers)
manifest["documents"]["examples"] = ["examples/answers/sample-appointments.json"]

sample = json.loads((ROOT / "implementation/content/shop.json").read_text())
sample["name"] = "Example Appointments"
sample["legalName"] = "Example Appointments"
sample["tagline"] = {language: "Sample appointments for evaluation." for language in sample["tagline"]}
sample["description"] = {language: "Choose an example service and an available time. All services, prices, images and contact details are sample content."
                         for language in sample["description"]}
sample["testimonials"] = []
write_json("implementation/content/shop.json", sample)
package = json.loads((ROOT / "implementation/package.json").read_text())
package["name"] = "appointment-booking-example"
package["scripts"]["start"] = "next start --hostname localhost"
package["scripts"]["dev"] = "npm run content && next dev --hostname localhost"
write_json("implementation/package.json", package)
lock = json.loads((ROOT / "implementation/package-lock.json").read_text())
lock["name"] = package["name"]
if "" in lock.get("packages", {}):
    lock["packages"][""]["name"] = package["name"]
write_json("implementation/package-lock.json", lock)

home = """import { setRequestLocale } from 'next-intl/server';
import { redirect } from 'next/navigation';

export default async function HomePage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  redirect(`/${locale}/services`);
}
"""
(ROOT / "implementation/src/app/[locale]/page.tsx").write_text(home)
description = """# Appointment Booking

An unreviewed evaluation example for selecting a service, choosing an available appointment, receiving a confirmation and cancelling through a private link. Existing booking, calendar and records components supply the underlying operations.

The default uses local records, the application's calendar and simulated mail. It needs no paid account or provider credentials. Deposits are zero; gift cards, promotions, memberships and home visits are disabled.

All services, prices, hours, addresses and images are marked sample content. The calendar feed supports calendar applications; scheduled reminders are not configured in this basic example.

No tests, builds, live providers or acceptance jobs were run for this entry. No quality, guardian, integration-tested or live-tested claim is made.
"""
(ROOT / "page/description.md").write_text(description)
(ROOT / "CONTRACT.md").write_text(description)
(ROOT / "README.md").write_text(description)
(ROOT / "SOURCE.md").write_text(
    "# Source\n\nGeneric application source: https://github.com/clodhub/webshop-recipe/tree/v0.4.0\n\n"
    f"Source archive SHA-256: `{BASE}`. Supplied licences and dependency notices are retained.\n")
(ROOT / "PROVENANCE.md").write_text(
    "# Provenance\n\nApplication source and supplied dependency records come from the generic Web Shop 0.4.0 archive named in SOURCE.md. "
    "Original dependency licences and notices remain included. This evaluation package has no new execution or review evidence.\n")
(ROOT / "INSTRUCTIONS.md").write_text("""# Appointment Booking evaluation example

Package `pkg:clod/com.clodhub/booking-recipe` 0.1.0. This entry is unreviewed and carries no guardian or quality claim.

## Answers and installation

Use `examples/answers/sample-appointments.json` unchanged for the basic example. It selects the owner's machine, local records, the application's calendar, simulated mail and no deposit. Choose `simulated` mode when designing the application.

An installing agent obtains the package from its catalogue bundle link, applies the owner's trust policy and assembles the recipe's selected components. Do not substitute live accounts or keys for the example.

Copy `examples/content/` to `content/` and `examples/public/images/` to `public/images/` in the assembled application. Keep all placeholder markers. The sample service names, prices, hours and contact details are not an owner's business content.

The booking setting is enabled; gift cards, promotions, memberships, home visits and live providers stay disabled. Optional deposit or hosted-provider configuration is not needed to load the basic example.

## Running the example

In the assembled application, install its declared dependencies and use its ordinary build command when the owner chooses to run it. `npm start` listens on localhost only. Open `http://localhost:3000/services`, choose a sample service, then select an available time at `/reserve`.

For a no-deposit booking, read the verification code in `/admin/outbox` using the locally configured administrator code. Confirm the appointment there, then use its cancellation link or calendar attachment. The local records file is `data/shop.ndjson`; retain it and stop the server before updates.

The calendar feed can be opened in a calendar application. Scheduled reminders and native applications are not configured by this basic example.

## Scope

No tests, builds, provider calls or acceptance jobs were run for this publication. There is no integration-tested or live-tested claim. Owner review and a suitable trust policy are required before execution.
""")
svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="240" viewBox="0 0 1000 240">
<rect width="1000" height="240" rx="20" fill="#141820"/>
<g fill="#f3f5f7" font-family="sans-serif" text-anchor="middle">
<text x="500" y="45" font-size="26">Appointment Booking</text>
<text x="150" y="125" font-size="20">Service choices</text>
<text x="390" y="125" font-size="20">Available times</text>
<text x="650" y="125" font-size="20">Booking records</text>
<text x="870" y="125" font-size="20">Calendar feed</text>
<text x="500" y="205" font-size="16">Sample content - evaluation entry - unreviewed</text>
</g><g stroke="#c3a97b" stroke-width="3"><path d="M240 118h55M480 118h70M745 118h45"/></g></svg>
"""
(ROOT / "page/diagram.svg").write_text(svg)
recipe["page"]["screenshots"] = []
for path in ("visual/definition.json", "visual/examples/connected.json"):
    value = json.loads((ROOT / path).read_text())

    def renamed(item):
        if isinstance(item, str):
            return item.replace(OLD, NAME).replace("Web Shop", "Appointment Booking")
        if isinstance(item, list):
            return [renamed(value) for value in item]
        if isinstance(item, dict):
            result = {key: renamed(value) for key, value in item.items()}
            if result.get("id") == NAME:
                result["version"] = "0.1.0"
            return result
        return item

    write_json(path, renamed(value))

manifest["images"] = [copy.deepcopy(image) for image in manifest["images"]
                      if image["path"] in ("images/reserve-desktop.png", "images/reserve-phone.png")]
for image in manifest["images"]:
    image["caption"] = "Sample appointment selection on a " + ("phone" if "phone" in image["path"] else "desktop screen")
for relative in ("implementation/apple/", "implementation/android/"):
    manifest["artefacts"] = [item for item in manifest["artefacts"] if not item["source"].startswith(relative)]
manifest["files"] = [item for item in manifest["files"] if not item["path"].startswith("examples/answers/")]
manifest["capabilities"]["writes"] = sorted({item["destination"] for item in manifest["artefacts"]})
listed = {item["path"] for item in manifest["files"]}
for extra in ("README.md", "examples/answers/sample-appointments.json"):
    if extra not in listed:
        manifest["files"].append({"path": extra, "executable": False})
manifest["files"].sort(key=lambda item: item["path"])
write_json("recipe.json", recipe)
write_json("component.json", manifest)
(ROOT / ".gitignore").write_text("authoring/private/\nnode_modules/\n.DS_Store\n")
