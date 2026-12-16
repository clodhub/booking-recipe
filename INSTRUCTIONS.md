# Appointment Booking evaluation example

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

### Writing the shop's content

Keep every price in the shop's currency. For optional home visits, set `geo` from `position` and keep eligibility, service radius and fees in the recipe.

Example files retain their placeholder markers. A live application refuses placeholder content and images.

The local allocator uses `data/capacity.sqlite`. All booking workers must share that durable file. Hosted deployments need a configured shared durable store.

## Scope

No tests, builds, provider calls or acceptance jobs were run for this publication. There is no integration-tested or live-tested claim. Owner review and a suitable trust policy are required before execution.
