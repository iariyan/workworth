# Guide content for the WorkWorth static site generator.
# Fee figures in the Upwork vs Fiverr guide were checked on 2026-12-27.
# Readers are told to verify current rates before relying on them.

GUIDES = [
    {
        "slug": "how-to-calculate-freelance-hourly-rate",
        "title": "How to Calculate Your Freelance Hourly Rate | WorkWorth",
        "description": "Work out a freelance hourly rate from your target income, real billable hours, expenses and taxes, with a worked example you can check line by line.",
        "h1": "How to calculate your freelance hourly rate",
        "intro": "A useful hourly rate is not a number you copy from someone else. It comes from three things you can write down: what you need to earn, how many hours you can actually bill, and what it costs you to stay in business.",
        "sections": [
            {
                "h2": "Start with the income you need, not the rate you want",
                "paras": [
                    "First decide what you want to pay yourself in a year. That figure should cover your rent or mortgage, food, transport, insurance, savings, and the time off you plan to take. If you start from a rate that merely sounds reasonable, you have no way of knowing whether it adds up to a living.",
                    "Be specific. Write a monthly amount you would be content with, multiply it by twelve, and treat that as your target salary. You can revise it later. What matters at this stage is that the number is yours, based on your bills, rather than a guess about what clients might accept.",
                ],
                "bullets": [
                    "Monthly amount you want to pay yourself",
                    "Money set aside for holidays and sick days",
                    "Savings or debt payments you want to cover",
                    "A small buffer for quiet months",
                ],
            },
            {
                "h2": "Count billable hours honestly",
                "paras": [
                    "This is where most rates go wrong. A forty-hour week does not mean forty billable hours. You also answer email, write proposals, chase invoices, do your accounts, learn new tools, and sit in meetings nobody pays for. For many freelancers, only part of the working week can be charged to a client.",
                    "Take an illustrative example. Suppose you work forty-eight weeks a year and can bill twenty-five hours in a typical week. That gives you 1,200 billable hours a year, not the 2,000 or so you would get if every working hour were paid. Divide by the smaller, honest number and the rate rises. That is not greed. It is arithmetic.",
                ],
                "bullets": [
                    "Weeks you will actually work in a year",
                    "Billable hours in a normal week",
                    "Time lost to admin, sales, and revisions",
                    "Time off you intend to take",
                ],
            },
            {
                "h2": "Add expenses and tax, then do the division",
                "paras": [
                    "Next, list what the business costs: software, hardware, phone, internet, insurance, professional fees, and any workspace you pay for. Then allow for tax. The amount you need to set aside depends on where you live and how your business is set up, so use your own figures or ask an accountant rather than borrowing a percentage from the internet.",
                    "Here is an illustrative example with round numbers. Say you want to pay yourself $60,000 a year, your expenses come to $6,000, and you set aside $14,000 for tax. You need $80,000 in revenue. If you can bill 1,200 hours, $80,000 divided by 1,200 is about $67 an hour. Round it to a clean figure you can say out loud without flinching, and you have a working rate.",
                ],
                "bullets": [
                    "Target pay for the year",
                    "Plus business expenses",
                    "Plus tax you expect to owe",
                    "Divided by realistic billable hours",
                ],
            },
            {
                "h2": "Mistakes that quietly make the rate too low",
                "paras": [
                    "The commonest mistake is dividing by every hour you work instead of every hour you bill. The second is forgetting tax until the bill arrives, which turns a decent year into a stressful one. The third is setting a rate once and never revisiting it, even after your expenses and experience have changed.",
                    "Check the result against your diary after a month or two. If you are billing far fewer hours than you assumed, the rate needs to go up or the workload needs to change. If every client says yes instantly and you are turning work away, that is information too. Treat the first figure as a starting point you test, not a verdict.",
                ],
                "bullets": [
                    "Dividing by total hours, not billable hours",
                    "Leaving tax out of the calculation",
                    "Forgetting unpaid time between projects",
                    "Never recalculating as costs change",
                ],
            },
        ],
        "faq": [
            (
                "Should I charge the same rate to every client?",
                "Not necessarily. Many freelancers keep one standard rate and adjust for rush work, very small jobs, or long-term arrangements. What matters is that any lower rate still makes sense against your costs, rather than being a discount you gave away in the moment.",
            ),
            (
                "What if the calculated rate feels too high?",
                "Check the inputs before you cut the rate. Maybe your billable hours are too pessimistic, or your target pay can be phased in over a year. Cutting the rate without changing anything else just means the same shortfall arrives later.",
            ),
            (
                "How often should I recalculate?",
                "Once a year is a sensible habit, and sooner if your expenses, tax position, or available hours change a lot. Put a date in your calendar so it does not depend on remembering.",
            ),
            (
                "Do I need a different rate for fixed-price work?",
                "You still need the hourly figure. For a fixed price, estimate the hours, multiply by your rate, then add room for the risk that the job takes longer than expected. Without the hourly base, a fixed price is only a guess.",
            ),
        ],
        "tools": [
            "hourly-rate-calculator",
            "billable-hours-calculator",
            "tax-set-aside-calculator",
        ],
    },
    {
        "slug": "hourly-vs-fixed-price-freelance",
        "title": "Hourly vs Fixed Price for Freelancers | WorkWorth",
        "description": "Hourly billing and fixed prices suit different jobs. Compare who carries the risk, how scope changes are handled, and how to quote each one safely.",
        "h1": "Hourly vs fixed price: which should you use?",
        "intro": "Neither option is better in general. Hourly billing and fixed prices simply put the risk in different places, and the right choice depends on how well the work can be described before it starts.",
        "sections": [
            {
                "h2": "When hourly billing fits",
                "paras": [
                    "Hourly billing suits work where nobody yet knows how long it will take. Debugging a problem with an unknown cause, advising on a project that is still taking shape, or helping with a stream of small tasks all fit here. The client pays for the time spent, and you are not punished because the job turned out to be bigger than it first looked.",
                    "The trade-off is that the client carries the uncertainty. Some clients dislike open-ended bills, and you have to track your time properly and be ready to explain it. Agree an estimate or a cap in advance where you can, and warn the client before you reach it, not after.",
                ],
                "bullets": [
                    "Scope is unclear or likely to change",
                    "Work arrives in small, unpredictable pieces",
                    "You are investigating before you can estimate",
                    "The client wants flexibility over certainty",
                ],
            },
            {
                "h2": "When a fixed price fits",
                "paras": [
                    "A fixed price suits work you can describe precisely: a defined set of pages, a logo with a stated number of concepts and revision rounds, a report of an agreed length. The client knows the cost up front, and if you finish efficiently, you keep the benefit of that efficiency.",
                    "In exchange, you carry the risk. If the job takes twice as long as you estimated, your effective hourly rate halves. That is why a fixed price needs a tight written scope, a limit on revisions, and a clear answer to what happens when the client asks for something extra.",
                ],
                "bullets": [
                    "Deliverables can be listed exactly",
                    "You have done similar work before",
                    "Revisions and rounds are capped in writing",
                    "Extras are quoted separately, not absorbed",
                ],
            },
            {
                "h2": "Pricing a fixed job without guessing",
                "paras": [
                    "Start from your hourly rate even when the client never sees it. Estimate the hours honestly, including meetings, revisions, and admin, then multiply. After that, add a margin for the unknowns. In an illustrative example, a job you expect to take twenty hours at $70 an hour comes to $1,400; adding a fifth for risk gives a fixed price of $1,680.",
                    "If the estimate feels shaky, split the work. Charge hourly, or a small fixed fee, for a discovery phase that defines the scope, then quote the main job once you know what it involves. Clients usually prefer that to a padded price built on guesswork, and you avoid signing up to a number you cannot defend.",
                ],
                "bullets": [
                    "Estimate hours, including meetings and revisions",
                    "Multiply by your hourly rate",
                    "Add a margin for unknowns",
                    "Split off discovery if the scope is vague",
                ],
            },
            {
                "h2": "Mistakes that cost money under both models",
                "paras": [
                    "The classic fixed-price mistake is a vague scope: 'a website' or 'some design work', with unlimited revisions implied. The classic hourly mistake is silent overrun, where the client only learns the cost when the invoice lands. Both come from the same place, which is not talking about money early enough.",
                    "Whichever model you choose, write down what is included, what is not, and how changes are priced. Send updates while there is still time to act on them. A short message saying the job is at seventy percent of the estimate, with a week to go, prevents most arguments.",
                ],
                "bullets": [
                    "Vague scope with unlimited revisions",
                    "No warning before an estimate is exceeded",
                    "Extras done free to keep the client happy",
                    "Nothing in writing about how changes are priced",
                ],
            },
        ],
        "faq": [
            (
                "Can I mix hourly and fixed pricing with one client?",
                "Yes, and it is often sensible. A fixed price for the defined deliverable, with hourly billing for extra requests or ongoing support, gives the client certainty on the main job and gives you protection on the open-ended parts.",
            ),
            (
                "What if a fixed-price job takes much longer than expected?",
                "First check whether the scope grew. If the client asked for more than was agreed, quote the extra work before doing it. If you simply underestimated, finish the job, note where the estimate went wrong, and price the next one with that lesson included.",
            ),
            (
                "Do clients prefer fixed prices?",
                "Many do, because the cost is known in advance. But a fixed price on unclear work usually means either a high price to cover the risk or a dispute later. Explaining that trade-off plainly tends to settle the question.",
            ),
            (
                "Should I show my hourly rate on a fixed-price quote?",
                "You do not have to. Most fixed-price quotes list the deliverables and the total. Keep the hourly calculation for yourself, so you know the price is grounded in something real.",
            ),
        ],
        "tools": [
            "freelance-project-pricing-calculator",
            "hourly-rate-calculator",
            "freelance-quote-generator",
        ],
    },
    {
        "slug": "how-to-price-a-retainer",
        "title": "How to Price a Freelance Retainer | WorkWorth",
        "description": "Price a monthly retainer from reserved hours, a fair discount, clear boundaries and rollover rules, so steady income does not become unlimited work.",
        "h1": "How to price a freelance retainer",
        "intro": "A retainer trades a discount for predictability: the client reserves your time each month, and you get income you can plan around. It works well when the hours, boundaries, and leftovers are agreed in writing before the first month starts.",
        "sections": [
            {
                "h2": "Be clear about what the retainer buys",
                "paras": [
                    "A retainer is not 'whatever the client needs this month'. It is a set amount of your time, or a defined set of recurring tasks, reserved in advance. The client is paying partly for the work and partly for the certainty that you will be available when they need you.",
                    "Write down what is included, how requests are made, and how quickly you will respond. If the client expects same-day turnaround, that is worth more than a relaxed weekly check-in, and the price should say so. Vagueness here is what turns a good retainer into a source of resentment.",
                ],
                "bullets": [
                    "Hours or tasks included each month",
                    "How requests are submitted",
                    "Response time you are committing to",
                    "What counts as urgent, and what it costs",
                ],
            },
            {
                "h2": "Price it from your hourly rate",
                "paras": [
                    "Start with your normal hourly rate and the number of hours being reserved. In an illustrative example, ten hours a month at $80 an hour is $800. A modest discount for the guaranteed, recurring income might bring that to $720. The discount is the price of predictability, and it should stay modest, because you are also giving up the freedom to sell those hours to someone else.",
                    "Also decide how extra hours are charged. The usual approach is your standard rate, agreed in advance, so there is no negotiation in the middle of a busy week. And be paid at the start of the month, not the end. A retainer paid in arrears is just an invoice with extra steps.",
                ],
                "bullets": [
                    "Reserved hours multiplied by your rate",
                    "A modest discount for guaranteed income",
                    "Extra hours at your standard rate",
                    "Payment due at the start of the month",
                ],
            },
            {
                "h2": "Settle rollover and expiry before month one",
                "paras": [
                    "Unused hours are the argument waiting to happen. If hours roll over forever, a quiet quarter becomes a huge backlog the client can call in all at once. If they expire at month end, some clients feel they are paying for nothing in a slow month.",
                    "A middle path works for many people: hours expire at the end of the month, or a limited amount rolls into the next month only. Whichever you choose, say it plainly in the agreement and remind the client mid-month if they have hours unused. That reminder is good service, and it stops the end-of-month scramble.",
                ],
                "bullets": [
                    "Whether unused hours expire or roll over",
                    "A cap on how much can roll over",
                    "A mid-month nudge if hours are unused",
                    "Notice period for ending the retainer",
                ],
            },
            {
                "h2": "Retainer mistakes to avoid",
                "paras": [
                    "The biggest mistake is discounting heavily and then letting the work expand anyway. The second is having no minimum term, so the client can cancel the moment a project ends, which removes the predictability you discounted for. A minimum of a few months, with a notice period after that, is a reasonable thing to ask for.",
                    "Track your time even though the fee is fixed. If you regularly work fifteen hours on a ten-hour retainer, you have evidence for a conversation about raising it. If you never record the hours, that conversation becomes a feeling, and feelings are easy for a client to wave away.",
                ],
                "bullets": [
                    "A big discount with no boundaries",
                    "No minimum term or notice period",
                    "Not tracking hours against the retainer",
                    "Letting scope creep in month after month",
                ],
            },
        ],
        "faq": [
            (
                "How big should the retainer discount be?",
                "Small enough that the guaranteed income is worth it, and no bigger. In the illustrative example above it was ten percent. If a client wants a much larger discount, reduce the hours or the response-time commitment instead of cutting the price further.",
            ),
            (
                "What if the client uses fewer hours than reserved?",
                "That is the nature of reserving time: you kept it free for them. Follow the rollover rule you agreed, remind them mid-month, and if the pattern continues, suggest a smaller retainer at renewal rather than quietly banking unused hours.",
            ),
            (
                "Should a retainer cover a fixed list of tasks instead of hours?",
                "It can, if the tasks are genuinely recurring and predictable, like monthly reports or routine updates. Price those tasks from the hours they take you, and keep the same rules for extras, rollover, and notice.",
            ),
            (
                "When should I raise a retainer price?",
                "At renewal, or when your tracked hours show the work has outgrown the agreement. Give notice in line with your agreement, and show the hours behind the change. Clients accept increases they can see the reason for.",
            ),
        ],
        "tools": [
            "monthly-retainer-calculator",
            "hourly-rate-calculator",
            "billable-hours-calculator",
        ],
    },
    {
        "slug": "upwork-vs-fiverr-fees",
        "title": "Upwork vs Fiverr Fees Compared | WorkWorth",
        "description": "Compare Upwork and Fiverr fees on the same job, including what the client pays and what payment processing takes, and check current rates before quoting.",
        "h1": "Upwork vs Fiverr fees: what you actually keep",
        "intro": "Platform fees decide what a job is worth to you, so they belong in your price from the start, not as a surprise at payout. The figures below were checked on 27 December 2026; fees change, so verify the current rate before you quote.",
        "sections": [
            {
                "h2": "What Upwork charges freelancers",
                "paras": [
                    "Upwork charges freelancers a variable service fee of 0 to 15 percent per contract, according to Upwork's freelancer pricing page (upwork.com/pricing/freelancer). Because the fee varies by contract, you cannot assume a single percentage applies to every job. Check the fee shown for the specific contract before you agree a price.",
                    "That range matters when you compare offers. A contract at the low end of the range leaves you with noticeably more than one at the high end, on exactly the same headline price. When you quote, work backwards from what you need to keep, using the fee that applies to that contract, and verify the current rate on Upwork's site.",
                ],
                "bullets": [
                    "Freelancer service fee: variable, 0-15%",
                    "Fee is set per contract, not one flat rate",
                    "Source: upwork.com/pricing/freelancer",
                    "Verify the current rate before quoting",
                ],
            },
            {
                "h2": "What Fiverr charges sellers and buyers",
                "paras": [
                    "On Fiverr, the seller is credited 80 percent of the order, which means a 20 percent commission. That applies to extras and tips as well as the base gig price, so a generous tip is also reduced by a fifth before it reaches you. There is no lower tier to work towards in the figures checked here; plan on keeping eighty cents of each dollar.",
                    "Buyers pay on top of the gig price: a service fee of 5.5 percent plus $3.50 on orders under $200. That does not come out of your share, but it does affect what the client feels they are paying. A gig priced at the top of a client's budget may look more expensive to them than the number you set, so verify the current rate when you price.",
                ],
                "bullets": [
                    "Seller keeps 80% of the order",
                    "20% commission includes extras and tips",
                    "Buyer fee: 5.5% plus $3.50 under $200",
                    "Verify the current rate before quoting",
                ],
            },
            {
                "h2": "The same $1,000 job on each platform",
                "paras": [
                    "Take an illustrative $1,000 job. On Fiverr, at a 20 percent commission, you are credited $800. On Upwork, the outcome depends on the contract's fee within the 0 to 15 percent range: at an illustrative 10 percent fee you would keep $900, at 15 percent you would keep $850, and at 0 percent the full $1,000. Same work, same headline price, three different pay packets.",
                    "The lesson is not that one platform is always cheaper. It is that you should price from the amount you need to receive. If you need $800 in hand from a Fiverr order, the gig price has to be $1,000, because $800 is eighty percent of it. Do that division before you publish the price, not after the order arrives.",
                ],
                "bullets": [
                    "Illustrative $1,000 job on Fiverr: keep $800",
                    "Illustrative $1,000 on Upwork at 10%: keep $900",
                    "Illustrative $1,000 on Upwork at 15%: keep $850",
                    "Always price backwards from what you must keep",
                ],
            },
            {
                "h2": "Payment processing and fee mistakes",
                "paras": [
                    "Off platform, getting paid has its own cost. Checked on 27 December 2026, Stripe's US pricing was 2.9 percent plus $0.30 per transaction, and PayPal's US rates were 2.99 percent for goods and services and 3.49 percent plus $0.49 for checkout. Those are far below a 20 percent commission, but they are not zero, and they vary by country and transaction type, so verify the current rate for your situation.",
                    "The common mistakes are quoting your normal rate on a platform without adding the fee on top, forgetting that Fiverr's commission also applies to extras and tips, and assuming an Upwork fee from a previous contract will apply to the next one. A two-minute check of the current fee, before you send the quote, prevents all three.",
                ],
                "bullets": [
                    "Stripe US: 2.9% plus $0.30, checked 2026-12-27",
                    "PayPal US goods and services: 2.99%",
                    "PayPal US checkout: 3.49% plus $0.49",
                    "Verify the current rate; fees change",
                ],
            },
        ],
        "faq": [
            (
                "Which platform is cheaper for freelancers?",
                "On the figures checked on 27 December 2026, Fiverr takes a flat 20 percent from sellers, while Upwork's freelancer fee varies from 0 to 15 percent per contract. That makes Upwork cheaper on fee alone in that range, but the fee for your specific contract is what counts, so verify the current rate.",
            ),
            (
                "Should I raise my price to cover platform fees?",
                "Yes, if you want to keep the same amount you would earn off platform. Divide the amount you need by what you keep: needing $800 on Fiverr means pricing at $1,000. Just remember the buyer also pays a fee on Fiverr, which affects how the total looks to them.",
            ),
            (
                "Does Fiverr take commission on tips?",
                "Yes. In the figures checked here, the seller is credited 80 percent including extras and tips, so tips are reduced by the same 20 percent. Verify the current rate, as platform terms change.",
            ),
            (
                "Are these fees still current?",
                "They were checked on 27 December 2026 against the sources named in this guide. Platforms revise fees without much warning, so always verify the current rate on the platform's own pricing page before quoting a job.",
            ),
        ],
        "tools": [
            "upwork-fee-calculator",
            "platform-fee-calculator",
            "freelance-income-calculator",
        ],
    },
    {
        "slug": "quote-vs-invoice-freelance",
        "title": "Quote vs Invoice: What's the Difference? | WorkWorth",
        "description": "A quote sets the price before work starts and an invoice asks for payment after. See what each document should contain and how one turns into the other.",
        "h1": "Quote vs invoice: what is the difference?",
        "intro": "A quote and an invoice look similar, and that is exactly why they get mixed up. The short version is timing: a quote comes before the work and proposes a price, while an invoice comes after and asks to be paid.",
        "sections": [
            {
                "h2": "A quote proposes the price before work starts",
                "paras": [
                    "A quote, sometimes called an estimate or proposal, tells the client what the work will cost and what it includes. It is the document you both point to when someone asks whether a task was part of the deal. A good quote lists the deliverables, the price, the timeline, and how long the price is valid.",
                    "That validity period matters more than people think. Without one, a client can return a year later expecting last year's price. Thirty days is a common choice. Also state what is not included, in plain words, because most disagreements are about work one side assumed was covered and the other never priced.",
                ],
                "bullets": [
                    "Deliverables, described specifically",
                    "Price, and what it does not include",
                    "Timeline and revision limits",
                    "How long the quoted price stays valid",
                ],
            },
            {
                "h2": "An invoice asks for payment for work done",
                "paras": [
                    "An invoice is a request for payment, usually sent when the work is delivered or at an agreed milestone. It needs its own invoice number, the date, your details, the client's details, a description of the work, the amount due, and the payment terms, including when it is due and how to pay.",
                    "Keep the description close to the quote's wording. If the quote said 'homepage design, two revision rounds' and the invoice says the same, the client's accounts person can match them without emailing you. Small consistencies like that are often the difference between being paid this week and next month.",
                ],
                "bullets": [
                    "Unique invoice number and date",
                    "Your details and the client's details",
                    "Description matching the quote",
                    "Amount due, due date, and how to pay",
                ],
            },
            {
                "h2": "How a quote turns into an invoice",
                "paras": [
                    "In a typical job the sequence is simple. You send a quote, the client accepts it in writing, you do the work, and then you invoice for the quoted amount. If the scope changed along the way, the extra work should have been quoted and accepted too, so the final invoice can show the original amount and the agreed extras as separate lines.",
                    "Deposits fit into the same flow. In an illustrative example, a $2,000 project might be invoiced as $1,000 before work starts and $1,000 on delivery. Each invoice refers back to the accepted quote, so nobody has to reconstruct the agreement from old emails. Number your invoices in sequence and keep copies; your future self, doing taxes, will be grateful.",
                ],
                "bullets": [
                    "Quote sent and accepted in writing",
                    "Extras quoted before they are done",
                    "Deposit invoice, if you take one",
                    "Final invoice matching the agreed total",
                ],
            },
            {
                "h2": "Mistakes that delay payment",
                "paras": [
                    "Sending an invoice with no due date invites the client to pay whenever. Sending one with no payment details guarantees a delay while they ask. And starting work from a verbal 'sounds good' with no accepted quote leaves you arguing about scope at the exact moment you want to be paid.",
                    "The other frequent mistake is treating a quote as a rough guess and then invoicing a different amount without warning. If the price has to change, say so before the work, in writing, and get agreement. Clients rarely object to an explained change; they object to surprises on an invoice.",
                ],
                "bullets": [
                    "No due date or payment details on the invoice",
                    "Work started without an accepted quote",
                    "Final amount differs from the quote, unexplained",
                    "Vague descriptions nobody can match to the quote",
                ],
            },
        ],
        "faq": [
            (
                "Is a quote legally binding?",
                "That depends on your country, the wording, and whether the client accepted it. In practice, treat an accepted quote as the agreement for scope and price, put the key terms in writing, and get proper advice if a large job is involved.",
            ),
            (
                "What is the difference between a quote and an estimate?",
                "An estimate is usually a rough indication that may change, while a quote is a firmer price for defined work. Whichever word you use, say clearly whether the figure is fixed or approximate, so the client is not guessing.",
            ),
            (
                "Can I invoice before the work is finished?",
                "Yes, if that is what you agreed. Deposits and milestone payments are normal on larger jobs. The quote should state the payment schedule, and each invoice should say which stage it covers.",
            ),
            (
                "What should I do if an invoice is not paid on time?",
                "Send a polite reminder with the invoice attached, then follow the late-payment terms you stated. This is another reason to put due dates and late fees in writing at the quote stage, before there is a problem.",
            ),
        ],
        "tools": [
            "freelance-quote-generator",
            "freelance-invoice-generator",
            "late-fee-calculator",
        ],
    },
    {
        "slug": "how-to-raise-freelance-rates",
        "title": "How to Raise Your Freelance Rates | WorkWorth",
        "description": "Raise your freelance rates without losing good clients: set the new rate, give proper notice, handle pushback, and avoid the mistakes that stall increases.",
        "h1": "How to raise your freelance rates",
        "intro": "Most freelancers wait too long to raise their rates, then worry about it for months. A calm process helps: decide the new rate from your numbers, tell clients with proper notice, and be ready for a few honest conversations.",
        "sections": [
            {
                "h2": "Decide the new rate from your numbers first",
                "paras": [
                    "Start where you started originally: what you need to earn, how many hours you can bill, and what the business costs now. If your expenses, tax, or experience have changed since you set the old rate, the calculation will show it. A raise grounded in your own figures is easier to explain than one based on a feeling that you should charge more.",
                    "Also look at your diary. If you are booked solid and turning work away, your rate is probably below what your time is worth to clients. If work is thin, a raise may still be right, but pair it with finding better-fit clients rather than expecting the same clients to fund the whole change.",
                ],
                "bullets": [
                    "Recalculate from income, hours, and costs",
                    "Check how full your diary really is",
                    "Pick one clear new rate, not a range",
                    "Decide the date it takes effect",
                ],
            },
            {
                "h2": "Tell existing clients early and plainly",
                "paras": [
                    "Give notice. For ongoing clients, telling them a month or more ahead, with the date the new rate starts, respects their budgeting and removes any sense of ambush. Keep the message short: what the new rate is, when it applies, and a brief, honest reason such as rising costs or expanded experience.",
                    "You do not need a long justification, and over-explaining can invite negotiation you did not intend. In an illustrative example, a short note might read: 'From 1 March my rate moves from $70 to $80 an hour. Work already booked before that date stays at the current rate.' That is complete. Send it, then let the client respond.",
                ],
                "bullets": [
                    "At least a month of notice where possible",
                    "New rate and start date, stated clearly",
                    "A brief reason, not a long defence",
                    "How already-booked work is treated",
                ],
            },
            {
                "h2": "New clients first, existing clients on a schedule",
                "paras": [
                    "The easiest place to start is with new enquiries: quote the new rate from today. Nobody has to be told anything, and you quickly learn whether the market accepts it. Existing clients can follow on the notice schedule you set, which spreads the awkward conversations out instead of stacking them into one week.",
                    "Some freelancers keep long-standing clients on the old rate for a while as a thank-you. That can be a kind choice, but put an end date on it. A permanent legacy rate quietly becomes your real rate, because the oldest clients are often the ones who send the most work.",
                ],
                "bullets": [
                    "Quote the new rate to new enquiries now",
                    "Move existing clients with notice",
                    "Time-limit any legacy rate you keep",
                    "Update your quote and invoice templates",
                ],
            },
            {
                "h2": "Handling pushback, and mistakes to avoid",
                "paras": [
                    "Some clients will push back, and a few may leave. That is not automatically a sign the raise was wrong. If a client cannot afford the new rate, you can reduce the scope, suggest a smaller package, or part on good terms and fill the time with work at the new rate. What you should not do is quietly keep the old rate while resenting every hour.",
                    "The common mistakes are apologising for the increase, raising rates in tiny steps so often that clients feel constantly billed more, and announcing a raise and then not applying it. Decide, communicate once, clearly, and then invoice at the new rate from the date you said. Consistency is what makes it normal.",
                ],
                "bullets": [
                    "Do not apologise for the new rate",
                    "Offer smaller scope, not a secret discount",
                    "Apply the raise on the date you announced",
                    "Expect some clients to leave, and plan for it",
                ],
            },
        ],
        "faq": [
            (
                "How much should I raise my rate by?",
                "Enough to matter, based on your recalculation rather than a round guess. In the illustrative example above the move was from $70 to $80 an hour. If the gap between your current rate and your calculated rate is large, you may phase it in over two increases with notice each time.",
            ),
            (
                "What if a good client says they cannot afford it?",
                "Ask what budget they do have, and see whether a reduced scope fits it. If not, agree a finishing date and leave the door open. Keeping them at the old rate indefinitely usually costs you more than the goodwill is worth.",
            ),
            (
                "Should I raise rates for work already booked?",
                "Generally no. Honour the rate that was agreed when the work was booked, and apply the new rate to work booked after your notice date. Saying so in your message builds trust and removes a common objection.",
            ),
            (
                "How often should I review my rates?",
                "Once a year is a good rhythm, alongside recalculating your costs and billable hours. Small, regular, well-communicated increases are far easier for clients to accept than one large jump after years of standing still.",
            ),
        ],
        "tools": [
            "rate-raise-calculator",
            "hourly-rate-calculator",
            "freelance-income-calculator",
        ],
    },
]
