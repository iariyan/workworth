"""Content data for the WorkWorth calculator pages.

Plain data only: no imports, no logic. The site builder reads CURRENCIES
and TOOLS and renders one page per tool.
"""

CURRENCIES = [
    ("USD", "USD — US dollar ($)"),
    ("EUR", "EUR — Euro (€)"),
    ("GBP", "GBP — British pound (£)"),
    ("CAD", "CAD — Canadian dollar ($)"),
    ("AUD", "AUD — Australian dollar ($)"),
    ("NZD", "NZD — New Zealand dollar ($)"),
    ("CHF", "CHF — Swiss franc (CHF)"),
    ("SEK", "SEK — Swedish krona (kr)"),
    ("NOK", "NOK — Norwegian krone (kr)"),
    ("DKK", "DKK — Danish krone (kr)"),
    ("PLN", "PLN — Polish złoty (zł)"),
    ("INR", "INR — Indian rupee (₹)"),
    ("PKR", "PKR — Pakistani rupee (Rs)"),
    ("BDT", "BDT — Bangladeshi taka (৳)"),
    ("AED", "AED — UAE dirham (د.إ)"),
    ("SAR", "SAR — Saudi riyal (ر.س)"),
    ("TRY", "TRY — Turkish lira (₺)"),
    ("ZAR", "ZAR — South African rand (R)"),
    ("BRL", "BRL — Brazilian real (R$)"),
    ("MXN", "MXN — Mexican peso ($)"),
    ("SGD", "SGD — Singapore dollar ($)"),
    ("HKD", "HKD — Hong Kong dollar ($)"),
    ("JPY", "JPY — Japanese yen (¥)"),
    ("KRW", "KRW — South Korean won (₩)"),
    ("CNY", "CNY — Chinese yuan (¥)"),
    ("IDR", "IDR — Indonesian rupiah (Rp)"),
    ("PHP", "PHP — Philippine peso (₱)"),
    ("VND", "VND — Vietnamese đồng (₫)"),
]


TOOLS = [
    {
        "slug": "hourly-rate-calculator",
        "kind": "hourly",
        "name": "Hourly rate calculator",
        "category": "Rates",
        "title": "Freelance Hourly Rate Calculator | WorkWorth",
        "description": "Work out the hourly rate you actually need from your income goal, expenses, tax, weeks worked and billable hours. Free, no sign-up, results update live.",
        "h1": "Freelance hourly rate calculator",
        "intro": (
            "Most freelancers pick an hourly rate by looking at what other people charge, then wonder why the money never quite adds up. "
            "This calculator works backwards instead: start with the income you want to keep, add your business costs and tax, and divide by the hours you can realistically bill. "
            "The number you get is a floor, not a ceiling — you can charge more, but charging less means the maths stops working."
        ),
        "formula": (
            "Gross income needed = target income ÷ (1 − tax rate) + annual expenses. "
            "Hourly rate = gross income needed ÷ (weeks worked × days per week × billable hours per day)."
        ),
        "explanation": (
            "The part people get wrong is billable hours. An eight-hour day rarely contains eight billable hours once email, admin, marketing and gaps between projects are counted, so be honest and use five or six if that is closer to your week. "
            "Weeks worked matters too: holidays, sick days and quiet periods are real, and your rate has to cover them. "
            "If the result looks high, the fix is usually more billable hours or lower expenses, not quietly accepting a rate that leaves you short every month."
        ),
        "example": (
            "Illustrative: you want to keep $60,000 a year, your expenses are $12,000, and you set aside 20% for tax. "
            "$60,000 ÷ 0.80 = $75,000, plus $12,000 of expenses gives $87,000 of gross income needed. "
            "Working 48 weeks × 5 days × 6 billable hours = 1,440 billable hours, so $87,000 ÷ 1,440 = $60.42 per hour."
        ),
        "faqs": [
            (
                "Should I base the rate on billable hours or total working hours?",
                "Billable hours. Clients only pay for the hours you can charge to them, so the rate has to carry the unpaid hours as well. If you divide by your full working week, you will underprice yourself by a wide margin.",
            ),
            (
                "What tax rate should I enter?",
                "Use a rough effective rate for your situation, including income tax and any self-employment or social charges you pay. It does not need to be exact to the decimal point. If you are unsure, a slightly higher estimate is safer than a lower one.",
            ),
            (
                "The result is higher than clients in my field seem to pay. What now?",
                "First check your inputs: expenses you do not really have, or billable hours set too low, will inflate the rate. If the inputs are honest, the gap tells you something useful — you may need a different niche, packaged offers, or more billable capacity. Cutting the rate without changing anything else just hides the problem.",
            ),
            (
                "How often should I redo this calculation?",
                "Once or twice a year is enough for most people, and whenever your expenses or income goal change a lot. Rent, software, insurance and tax rules all move. A rate set three years ago is probably not covering today's costs.",
            ),
            (
                "Does this rate include profit or savings?",
                "Only if you build them into your target income. Many freelancers add a margin on top for savings, slow months and retirement. Treat that as part of the goal, not as whatever happens to be left over.",
            ),
        ],
        "related": [
            "day-rate-calculator",
            "billable-hours-calculator",
            "rate-raise-calculator",
        ],
    },
    {
        "slug": "freelance-project-pricing-calculator",
        "kind": "project",
        "name": "Project pricing calculator",
        "category": "Pricing",
        "title": "Freelance Project Pricing Calculator | WorkWorth",
        "description": "Price a fixed-fee project from estimated hours, your rate, contingency, rush fees and expenses, so the quote still works when the job runs long.",
        "h1": "Freelance project pricing calculator",
        "intro": (
            "Fixed-fee projects are where freelancers quietly lose money: the estimate was optimistic, revisions ran on, and the effective hourly rate sank. "
            "This calculator builds the price up from hours, then adds room for the things that always happen — a contingency for surprises, a rush fee if the deadline is tight, and expenses at cost. "
            "You end up with a number you can defend to a client and, more importantly, to yourself."
        ),
        "formula": (
            "Labour = (work hours + revision hours) × hourly rate. "
            "Total = labour × (1 + contingency) × (1 + rush fee) + expenses."
        ),
        "explanation": (
            "Revision hours deserve their own line because they are the first thing forgotten in an estimate. Even a tidy project usually needs a round or two of changes, calls and fixes. "
            "Contingency is not padding for its own sake; it covers the unknowns you cannot scope yet, and 10% is a modest starting point for familiar work. "
            "Keep expenses separate and visible — stock, fonts, travel, subcontractors — so they do not eat into your labour. If a client pushes back on price, reduce the scope rather than deleting the contingency and hoping."
        ),
        "example": (
            "Illustrative: a project takes 20 hours of work plus 4 hours of revisions at $80 per hour, so labour is 24 × $80 = $1,920. "
            "Add 10% contingency and the subtotal is $2,112; a 15% rush fee brings it to $2,428.80. "
            "Add $120 of expenses and the quote total is $2,548.80."
        ),
        "faqs": [
            (
                "How much contingency should I add?",
                "For work you have done many times, 5–10% is reasonable. For a new client, vague brief or unfamiliar technology, 15–25% is more honest. The less you can pin down before starting, the more room the price needs.",
            ),
            (
                "Should the client see the contingency and rush fee?",
                "That is your call. Many freelancers present one fixed price and keep the breakdown internal. If a rush fee applies, naming it openly usually helps, because the client can choose a normal deadline instead.",
            ),
            (
                "What if the project finishes faster than estimated?",
                "Then the fixed price worked in your favour, which is fair — the client bought certainty, and you carried the risk if it ran long. Do not refund the difference unless your agreement says so. Just note the real hours so your next estimate is better.",
            ),
            (
                "How do I stop scope creep eating the margin?",
                "Write down what is included, how many revision rounds that covers, and what extra work costs per hour. When a new request arrives, price it as a small add-on before doing it. A short email confirming the extra cost prevents most arguments.",
            ),
            (
                "Should expenses be marked up?",
                "Some freelancers add a small handling margin, others pass expenses through at cost. Either is fine if it is agreed up front. What matters is that expenses never come out of your labour by accident.",
            ),
        ],
        "related": [
            "hourly-rate-calculator",
            "freelance-quote-generator",
            "monthly-retainer-calculator",
        ],
    },
    {
        "slug": "freelance-income-calculator",
        "kind": "income",
        "name": "Income & take-home calculator",
        "category": "Money",
        "title": "Freelance Income Calculator | WorkWorth",
        "description": "See what you actually keep from freelance income after platform fees, business expenses and tax. Enter a month or a project and get your real take-home.",
        "h1": "Freelance income and take-home calculator",
        "intro": (
            "A $10,000 month sounds great until the platform takes its cut, the software bills land, and tax is due. "
            "This calculator strips those layers away in order so you can see the amount that is genuinely yours to spend or save. "
            "Use it on a single project, a month, or a whole year — the proportions are what matter."
        ),
        "formula": (
            "Profit before tax = gross income − platform fees − business expenses. "
            "Take-home = profit before tax × (1 − tax rate)."
        ),
        "explanation": (
            "Order matters here. Platform fees come off the top because you never receive that money, and expenses come next because they are the cost of earning the income. "
            "Tax is worked out on what is left, which is roughly how most tax systems treat business profit, though your exact rules will differ. "
            "The common mistake is spending from the gross figure and treating tax as a surprise. Run this before you commit the money, not after."
        ),
        "example": (
            "Illustrative: you invoice $10,000, the platform fee is 8% ($800), and your expenses for the period are $2,700. "
            "$10,000 − $800 − $2,700 = $6,500 of profit before tax. "
            "Setting aside 20% for tax ($1,300) leaves a take-home of $5,200."
        ),
        "faqs": [
            (
                "Is the tax figure here what I will actually owe?",
                "No, it is an estimate based on the percentage you enter. Real tax depends on your country, deductions, other income and how your business is set up. Use this for planning, and get proper advice for filing.",
            ),
            (
                "What counts as a business expense?",
                "Anything you pay for to do the work: software, hardware, hosting, subcontractors, professional insurance, training and a share of home-office costs where allowed. Keep receipts as you go. Small subscriptions add up faster than people expect.",
            ),
            (
                "My income varies a lot month to month. How should I use this?",
                "Run it on a quarter or a year instead of a single month to smooth out the swings. You can also try a quiet month and a busy month side by side. Planning around your average, with a buffer, beats planning around your best month.",
            ),
            (
                "Why is my take-home so much lower than my invoiced amount?",
                "Because fees, expenses and tax each take a slice, and together they are often 40–50% of gross for platform-based work. That is normal, not a sign you are doing something wrong. It is exactly why rates need to be set from the take-home backwards.",
            ),
        ],
        "related": [
            "tax-set-aside-calculator",
            "platform-fee-calculator",
            "hourly-rate-calculator",
        ],
    },
    {
        "slug": "upwork-fee-calculator",
        "kind": "fee",
        "name": "Upwork fee calculator",
        "category": "Fees",
        "title": "Upwork Fee Calculator | WorkWorth",
        "description": "Calculate what you keep from an Upwork contract after the freelancer service fee, and what to charge so the amount you need actually lands in your account.",
        "h1": "Upwork fee calculator",
        "intro": (
            "Upwork's freelancer service fee is not one fixed percentage any more — it varies by contract, so the fee on your next job may not match the last one. "
            "This calculator lets you enter the fee percentage from your own contract offer and see exactly what you keep. "
            "It also works backwards: tell it what you need to receive, and it shows the amount to charge so the fee does not short-change you."
        ),
        "formula": (
            "Fee = contract amount × fee percentage, and you receive the rest. "
            "To net a target amount, charge target ÷ (1 − fee percentage)."
        ),
        "explanation": (
            "Because the fee is variable, do not price from memory or from a percentage someone quoted in a forum post last year. Check the fee shown on the specific contract before you accept it, including how bonuses are treated. "
            "If you need a particular amount in hand, gross the price up rather than absorbing the fee and hoping to make it back later. "
            "Also remember the fee is only one layer: payment withdrawal costs, currency conversion and tax still come after it."
        ),
        "example": (
            "Illustrative: on a $1,000 contract with an illustrative 10% fee, Upwork keeps $100 and you receive $900. "
            "If you need the full $1,000 in hand at that same 10% fee, charge $1,000 ÷ 0.90 = $1,111.11. "
            "Your actual fee percentage may be lower or higher, so swap in the figure from your contract."
        ),
        "faqs": [
            (
                "What percentage does Upwork charge freelancers?",
                "It varies by contract rather than being one flat rate. Upwork states the freelancer service fee can range from 0% to 15% per contract, and it applies to earnings including bonuses. Always check the fee shown for your specific contract, because that is the number that counts.",
            ),
            (
                "Does the fee apply to bonuses and milestones?",
                "Yes, the service fee applies to what you earn on the contract, including bonuses. That is worth knowing before you agree to a bonus-heavy structure. The calculator treats the whole amount the same way.",
            ),
            (
                "Should I raise my rate to cover the fee?",
                "If you have a target amount you need to receive, yes — price so the fee comes out of the client's payment, not your income. Many freelancers simply build it into their Upwork rate. Just make sure the final price still makes sense for the work.",
            ),
            (
                "Are there other costs after the service fee?",
                "Usually, yes. Withdrawing money, converting currency and paying tax can all take a further slice depending on where you live. Run the result through the income calculator to see the full picture.",
            ),
        ],
        "related": [
            "platform-fee-calculator",
            "freelance-income-calculator",
            "hourly-rate-calculator",
        ],
        "source": (
            "Upwork pricing for freelancers",
            "https://www.upwork.com/pricing/freelancer",
            "Upwork's freelancer service fee is variable, from 0% to 15% per contract, and applies to earnings including bonuses. "
            "The percentage in this calculator is editable for that reason — check the fee on your own contract before pricing. "
            "Facts checked 2026-12-27; verify on the source page, as platform pricing changes.",
        ),
    },
    {
        "slug": "platform-fee-calculator",
        "kind": "platformfee",
        "name": "Platform fee comparison",
        "category": "Fees",
        "title": "Platform Fee Comparison Calculator | WorkWorth",
        "description": "Compare what you keep from the same payment on Fiverr, Upwork, Stripe and PayPal, including fixed per-transaction charges, before you pick where to bill.",
        "h1": "Freelance platform fee comparison calculator",
        "intro": (
            "The same $1,000 job can leave you with very different amounts depending on where the money moves. "
            "Marketplaces charge for bringing you the client, while payment processors only charge for moving the money — and that difference is worth seeing in plain numbers. "
            "Enter an amount and compare what lands in your account on each route."
        ),
        "formula": (
            "You keep = amount − (amount × percentage fee) − fixed fee. "
            "Each platform is calculated separately so fixed charges are not hidden inside a percentage."
        ),
        "explanation": (
            "Percentages look small until you multiply them by a year of income, so compare on a realistic amount, not a round $100. "
            "Fixed per-transaction fees matter most on small payments: a $0.30 charge is trivial on $1,000 and painful on $10. "
            "Fees are not the whole story, though — a marketplace that brings steady work may be worth more than a cheaper route where you find every client yourself. "
            "Use the comparison to price with your eyes open, not to chase the lowest percentage at any cost."
        ),
        "example": (
            "Illustrative: on a $1,000 payment, Fiverr's 20% commission leaves you $800. "
            "Stripe at 2.9% + $0.30 takes $29.30 and leaves $970.70, while PayPal at 2.99% takes $29.90 and leaves $970.10. "
            "Upwork at an illustrative 10% would leave $900, but its fee varies by contract, so edit that figure to match your own."
        ),
        "faqs": [
            (
                "Why is Fiverr's cut so much bigger than Stripe's?",
                "They sell different things. Fiverr is a marketplace that brings buyers to your gig, so its commission pays for that demand. Stripe only processes a payment from a client you already found, which is why the fee is far lower.",
            ),
            (
                "Are these fee percentages fixed forever?",
                "No. Platforms change pricing, and rates differ by country, payment type and account. The figures here were checked on 2026-12-27 and are editable where they vary. Verify the current rate on the platform's own pricing or legal pages before relying on it.",
            ),
            (
                "What about currency conversion?",
                "Conversion is usually an extra cost on top of the fees shown here, and it is easy to overlook. If you bill in one currency and spend in another, check the conversion margin your platform or bank applies. On large payments it can rival the fee itself.",
            ),
            (
                "Should I move clients off a marketplace to save fees?",
                "Only where the platform's terms allow it. Marketplaces generally prohibit taking clients off-platform to avoid fees, and breaking that rule can get an account closed. For clients you found yourself, billing directly through a processor is normally the cheaper route.",
            ),
            (
                "Which option is cheapest for small payments?",
                "Fixed fees decide that. A percentage-only fee scales down with the amount, while a fixed charge stays the same, so processors with a fixed component hurt most on tiny invoices. Compare using your typical invoice size, not an average.",
            ),
        ],
        "related": [
            "upwork-fee-calculator",
            "freelance-income-calculator",
            "freelance-invoice-generator",
        ],
        "source": (
            "Fiverr Payment Terms of Service",
            "https://www.fiverr.com/legal-portal/legal-terms/payment-terms-of-service",
            "Reference figures checked 2026-12-27: Fiverr credits sellers 80% of the purchase amount (a 20% commission); "
            "Stripe's standard US card rate is 2.9% + $0.30 per transaction; PayPal's US goods and services rate is 2.99%; "
            "Upwork's freelancer fee is variable at 0–15% per contract, so the 10% shown here is only an editable example. "
            "Rates vary by country and change over time — verify current pricing with each provider before you bill.",
        ),
    },
    {
        "slug": "freelance-quote-generator",
        "kind": "quote",
        "name": "Quote generator",
        "category": "Documents",
        "title": "Freelance Quote Generator | WorkWorth",
        "description": "Build a clean, itemised freelance quote with line items, tax, deposit and validity date, ready to print or save as a PDF. Free, in your browser, no sign-up.",
        "h1": "Freelance quote generator",
        "intro": (
            "A quote is often the first document a client sees from you, and a scruffy one quietly undermines the price on it. "
            "This generator turns your line items into a tidy, itemised quote with tax, a deposit amount and a date the price holds until. "
            "Fill it in, check the totals, then print it or save it as a PDF to send."
        ),
        "formula": (
            "Subtotal = sum of (quantity × unit price) for each line item. "
            "Total = subtotal + tax, and the deposit due is the chosen percentage of that total."
        ),
        "explanation": (
            "Itemise enough that the client can see what they are paying for, but not so much that every line becomes a negotiation. Grouping work into three to six clear items usually reads best. "
            "Always include a validity period — a price quoted today may not hold in three months when your schedule and costs have moved. "
            "Asking for a deposit is normal for project work and filters out clients who were never serious. State when the balance is due, too, so there is no awkward conversation later."
        ),
        "example": (
            "Illustrative: three landing pages at $250 each come to $750, plus a $100 setup fee gives a subtotal of $850. "
            "With no tax to add, the quote total is $850. "
            "A 50% deposit means $425 is due before work starts and $425 on completion."
        ),
        "faqs": [
            (
                "What is the difference between a quote and an invoice?",
                "A quote is an offer: it says what the work will cost before the client agrees. An invoice is a request for payment, usually after the work is done or a milestone is reached. Sending a quote first, then invoicing against it, keeps both sides clear.",
            ),
            (
                "How long should a quote stay valid?",
                "Fourteen to thirty days is common for freelance work. Shorter is fine if your schedule fills quickly. Whatever you choose, write the date on the quote so an old price cannot be resurrected months later.",
            ),
            (
                "Should I ask for a deposit?",
                "For most project work, yes — 30–50% up front is a normal range. It covers your initial time and shows the client is committed. For long projects, split the rest into milestones rather than one final payment.",
            ),
            (
                "What should I do if the client wants changes after accepting?",
                "Price the change and confirm it in writing before doing the extra work, even if it is just a short email. Small additions feel harmless one at a time and add up to unpaid days. A revised quote keeps everyone honest.",
            ),
        ],
        "related": [
            "freelance-invoice-generator",
            "freelance-project-pricing-calculator",
            "monthly-retainer-calculator",
        ],
    },
    {
        "slug": "freelance-invoice-generator",
        "kind": "invoice",
        "name": "Invoice generator",
        "category": "Documents",
        "title": "Freelance Invoice Generator | WorkWorth",
        "description": "Create a professional freelance invoice with line items, tax, amount already paid and balance due, ready to print or save as PDF. Free and no sign-up needed.",
        "h1": "Freelance invoice generator",
        "intro": (
            "Clients pay clear invoices faster than confusing ones. "
            "This generator builds an itemised invoice with your details, the work done, tax, anything already paid, and the balance still due — the things a client's accounts person actually looks for. "
            "Print it or save it as a PDF and send it the day the work is finished, not at the end of the month."
        ),
        "formula": (
            "Subtotal = sum of (quantity × unit price) for each line item, plus tax where it applies. "
            "Balance due = invoice total − amount already paid."
        ),
        "explanation": (
            "Give every invoice a unique number and keep a copy; your future self, doing taxes, will be grateful. "
            "State the payment terms plainly — due date, accepted methods, and any late fee you agreed with the client beforehand. "
            "If a deposit was paid, show it as a deduction so the balance due is unmistakable and nobody pays twice. "
            "The most common cause of slow payment is not malice, it is a missing detail that sends the invoice back to you for correction."
        ),
        "example": (
            "Illustrative: 12 hours at $75 per hour comes to $900, plus $45 of expenses gives an invoice total of $945 with no tax added. "
            "If the client already paid a $300 deposit, the balance due shown on the invoice is $645. "
            "That single line prevents the most common payment mix-up."
        ),
        "faqs": [
            (
                "What must a freelance invoice include?",
                "Your name and contact details, the client's details, a unique invoice number, the date, a description of the work, the amount, tax where it applies, and how and when to pay. Requirements vary by country, especially for tax registration numbers. Check your local rules if you are unsure.",
            ),
            (
                "When should I send the invoice?",
                "As soon as the work or milestone is complete, while it is fresh in the client's mind. Waiting until month-end adds weeks to your payment time for no benefit. If terms are 14 days, the clock starts when the invoice lands.",
            ),
            (
                "What payment terms should I set?",
                "Fourteen days is a reasonable default for freelance work, and seven is fine for small jobs. Thirty days is common with larger companies but stretches your cash flow. Whatever you choose, agree it before starting, not on the invoice as a surprise.",
            ),
            (
                "Can I charge a late fee if the invoice is not paid?",
                "Only if it was agreed in advance or your local law allows it, and the rate should be stated on the invoice or contract. A modest fee plus a polite reminder usually works better than threats. The late fee calculator can work out the amount.",
            ),
            (
                "Do I need to add tax to my invoice?",
                "That depends on where you and the client are, and whether you are registered for VAT, GST or sales tax. If you are not registered and not required to be, you generally invoice without it. When in doubt, ask an accountant once rather than guessing every month.",
            ),
        ],
        "related": [
            "freelance-quote-generator",
            "late-fee-calculator",
            "freelance-income-calculator",
        ],
    },
    {
        "slug": "monthly-retainer-calculator",
        "kind": "retainer",
        "name": "Retainer calculator",
        "category": "Pricing",
        "title": "Monthly Retainer Calculator | WorkWorth",
        "description": "Work out a fair monthly retainer from reserved hours and your hourly rate, with an optional discount, and see the effective rate you are really charging.",
        "h1": "Freelance monthly retainer calculator",
        "intro": (
            "A retainer sells certainty on both sides: the client gets guaranteed access to your time, and you get income you can plan around. "
            "This calculator prices that reserved time from your hourly rate, applies any discount you choose to offer, and shows the effective rate underneath. "
            "That last number is the one to watch, because retainers have a way of quietly expanding."
        ),
        "formula": (
            "Monthly retainer = reserved hours × hourly rate × (1 − discount). "
            "Effective rate = monthly retainer ÷ hours actually used."
        ),
        "explanation": (
            "A discount can make sense — guaranteed monthly income is worth something — but keep it modest and deliberate, not a reflex. "
            "Decide in writing what happens to unused hours: most freelancers let them expire, because the client bought availability, not a bank of hours. "
            "Just as important is the overage rule: hours beyond the retainer should bill at your normal rate, agreed before the first busy month. "
            "Review the arrangement every few months against the hours actually used, and adjust before resentment builds on either side."
        ),
        "example": (
            "Illustrative: a client reserves 20 hours a month at your $100 hourly rate, which is $2,000 of time. "
            "With a 10% retainer discount, the monthly fee is $1,800. "
            "If the client uses all 20 hours, your effective rate is $90 per hour."
        ),
        "faqs": [
            (
                "How much discount should a retainer get?",
                "Many freelancers offer 0–15%, depending on how much stability the retainer brings. A large, reliable monthly commitment can justify more than a small one. Never discount so far that the effective rate falls below what your hourly calculation says you need.",
            ),
            (
                "Should unused retainer hours roll over?",
                "Usually not, or only for a short window. The client is paying for reserved capacity, and rolling hours over indefinitely turns the retainer into a debt you owe. Whatever you decide, put it in the agreement in plain language.",
            ),
            (
                "What if the client regularly uses more hours than reserved?",
                "Bill the extra hours at your standard rate, as agreed, and raise the retainer size at the next review. If overages happen every month, the retainer is simply too small. Renegotiating early is easier than absorbing it silently.",
            ),
            (
                "How long should a retainer agreement run?",
                "A minimum term of three months is common, then rolling monthly with a notice period. That gives both sides stability without locking anyone in forever. Include a review point so the fee can move with your rates.",
            ),
        ],
        "related": [
            "hourly-rate-calculator",
            "freelance-project-pricing-calculator",
            "billable-hours-calculator",
        ],
    },
    {
        "slug": "billable-hours-calculator",
        "kind": "billable",
        "name": "Billable hours calculator",
        "category": "Time",
        "title": "Billable Hours Calculator | WorkWorth",
        "description": "Find your real billable hours and utilisation rate from your working week, then see what that capacity is worth at your hourly rate over a full year.",
        "h1": "Freelance billable hours calculator",
        "intro": (
            "You do not have forty billable hours in a forty-hour week, and pretending otherwise is how rates end up too low. "
            "This calculator separates the hours clients pay for from the admin, marketing and gaps that fill the rest of the week. "
            "Knowing your real capacity tells you what your rate must be — and whether you are actually full."
        ),
        "formula": (
            "Utilisation = billable hours ÷ total working hours. "
            "Annual capacity value = billable hours per week × weeks worked × hourly rate."
        ),
        "explanation": (
            "Track a normal week or two before trusting your guess; most people overestimate billable time by a surprising amount. "
            "Utilisation in the 60–75% range is common for solo freelancers who also do their own sales and admin. "
            "If yours is far lower, the problem may be too much unpaid work, too many small clients, or meetings that could be emails. "
            "Raising utilisation is often easier money than raising rates, but only up to the point where quality and sanity start to slip."
        ),
        "example": (
            "Illustrative: in a 40-hour week you bill 28 hours, so your utilisation is 28 ÷ 40 = 70%. "
            "At $80 per hour that is $2,240 of billable work a week. "
            "Over 48 working weeks, 28 × 48 = 1,344 billable hours worth $107,520 before expenses and tax."
        ),
        "faqs": [
            (
                "What is a good utilisation rate for a freelancer?",
                "There is no single right number, but many solo freelancers land between 60% and 75%. Agencies often target higher because staff there do less of their own marketing. If you are consistently above 85%, you probably have no time left to find the next client.",
            ),
            (
                "What counts as non-billable time?",
                "Email, invoicing, proposals, marketing, learning, bookkeeping and time between projects. Some client communication may be billable if your agreement says so. The honest test is simple: can you put it on an invoice?",
            ),
            (
                "How do I increase billable hours without working longer?",
                "Batch admin into set blocks, template the documents you send repeatedly, and say no to meetings without an agenda. Fewer, larger clients usually means less unpaid coordination than many small ones. Small leaks, fixed weekly, add up to real hours.",
            ),
            (
                "Why does this matter for my hourly rate?",
                "Because your rate is your income goal divided by billable hours, not by hours at your desk. Overstate the hours and the rate comes out too low, every single week. This calculator gives you the honest denominator.",
            ),
        ],
        "related": [
            "hourly-rate-calculator",
            "day-rate-calculator",
            "monthly-retainer-calculator",
        ],
    },
    {
        "slug": "day-rate-calculator",
        "kind": "dayrate",
        "name": "Day rate calculator",
        "category": "Rates",
        "title": "Freelance Day Rate Calculator | WorkWorth",
        "description": "Convert your hourly rate into a fair day rate based on real billable hours in a day, and check what a week or month of booked days adds up to.",
        "h1": "Freelance day rate calculator",
        "intro": (
            "Plenty of clients, especially agencies and production teams, buy time by the day rather than the hour. "
            "This calculator turns your hourly rate into a day rate using the billable hours a day genuinely contains, not the hours you spend at your desk. "
            "It also shows what a booked week is worth, which helps when a client asks for a block of days."
        ),
        "formula": (
            "Day rate = hourly rate × billable hours per day. "
            "Weekly value = day rate × days booked per week."
        ),
        "explanation": (
            "The trap is multiplying by eight. A working day includes breaks, messages and setup, so six billable hours is a more honest basis for most people — and if a client books your whole day, they are also buying the fact that you cannot sell that time to anyone else. "
            "Decide what a day means in your agreement: start and finish times, what happens if the day runs long, and whether half days exist. "
            "Rounding to a clean figure is fine and normal. Just round from the real number, not from a guess."
        ),
        "example": (
            "Illustrative: at $80 per hour with 6 billable hours in a day, your day rate is $80 × 6 = $480. "
            "A five-day booking is therefore worth $2,400. "
            "If you rounded the day rate to $500 for simplicity, that week would come to $2,500."
        ),
        "faqs": [
            (
                "Should a day rate be eight times my hourly rate?",
                "Only if you genuinely bill eight hours a day, which few freelancers do. Using your real billable hours keeps the day rate consistent with your hourly pricing. If a client expects a long on-site day, price that honestly instead.",
            ),
            (
                "Should I offer a discount for a full week?",
                "A small one can be reasonable because a block booking saves you marketing and admin time. Keep it modest and explicit, so the standard day rate stays intact. Deep discounts for volume have a habit of becoming the permanent rate.",
            ),
            (
                "What about half days?",
                "Many freelancers price a half day at 55–65% of the full day, since travel and setup still happen. Others avoid half days entirely because they fragment the week. Either approach works if it is stated up front.",
            ),
            (
                "What if the day runs over the agreed hours?",
                "Agree the rule before the booking: extra hours at your hourly rate is the simplest option. Note the overrun the same day and confirm it by email. Surprises on the invoice are what cause disputes.",
            ),
        ],
        "related": [
            "hourly-rate-calculator",
            "billable-hours-calculator",
            "rate-raise-calculator",
        ],
    },
    {
        "slug": "rate-raise-calculator",
        "kind": "rateraise",
        "name": "Rate raise calculator",
        "category": "Rates",
        "title": "Rate Raise Calculator for Freelancers | WorkWorth",
        "description": "See what a rate increase is worth over a year, how big the percentage jump is, and how many hours you could afford to lose before the raise stops paying.",
        "h1": "Freelance rate raise calculator",
        "intro": (
            "Raising your rate feels risky, so it helps to see the numbers instead of imagining the worst. "
            "This calculator shows the percentage increase, what it adds over a year at your current workload, and how much work you could lose before you were worse off. "
            "That last figure is usually the one that settles the nerves."
        ),
        "formula": (
            "Percentage increase = (new rate − old rate) ÷ old rate. "
            "Extra annual income = rate increase × billable hours per week × weeks worked."
        ),
        "explanation": (
            "Small increases compound quietly: a few dollars an hour, across a year of billable time, is real money. "
            "The break-even view matters because the fear is always losing clients — yet at a higher rate you can afford to lose some hours and still come out ahead, with time back besides. "
            "Give existing clients notice and a short, plain reason: rising costs, more experience, demand for your time. "
            "New clients simply get the new rate, no announcement needed."
        ),
        "example": (
            "Illustrative: raising your rate from $70 to $80 per hour is an increase of $10, which is $10 ÷ $70 ≈ 14.3%. "
            "At 20 billable hours a week for 48 weeks, that is 960 hours, so the raise adds $9,600 a year if your workload stays the same. "
            "You could bill about 12.5% fewer hours at the new rate and still earn the same as before."
        ),
        "faqs": [
            (
                "How much should I raise my rate at once?",
                "For existing clients, 5–15% with notice is a common, defensible range. If your rate has not moved in years, a larger correction may be overdue. New clients can start at the full new rate straight away.",
            ),
            (
                "How do I tell clients about a rate increase?",
                "Briefly, in writing, with a date it takes effect. A sentence or two of context is enough; long justifications invite negotiation. Clients who value the work usually accept a reasonable increase without drama.",
            ),
            (
                "What if a client says no?",
                "Decide in advance what you will do: keep them at the old rate for a fixed period, reduce the scope, or part ways politely. Having the answer ready stops you caving on the spot. One client leaving is not proof the raise was wrong.",
            ),
            (
                "How often should I review my rates?",
                "At least once a year, even if you decide to leave them unchanged. Costs rise every year, so a frozen rate is a slow pay cut. Tying the review to a fixed date makes it routine rather than a crisis.",
            ),
        ],
        "related": [
            "hourly-rate-calculator",
            "day-rate-calculator",
            "monthly-retainer-calculator",
        ],
    },
    {
        "slug": "tax-set-aside-calculator",
        "kind": "taxsetaside",
        "name": "Tax set-aside calculator",
        "category": "Money",
        "title": "Freelance Tax Set-Aside Calculator | WorkWorth",
        "description": "Work out how much of each payment to put aside for tax, based on your profit and chosen percentage, so the tax bill never arrives as a nasty surprise.",
        "h1": "Freelance tax set-aside calculator",
        "intro": (
            "The classic freelance mistake is spending money that was never really yours, then meeting the tax bill with an empty account. "
            "This calculator turns your profit and a set-aside percentage into a simple rule: this much of every payment goes into a separate pot, untouched. "
            "It takes ten seconds per invoice and removes one of the biggest stresses of working for yourself."
        ),
        "formula": (
            "Amount to set aside = profit × set-aside percentage. "
            "What you can safely spend = profit − amount set aside."
        ),
        "explanation": (
            "Base the percentage on profit, not on the full invoice amount, unless your expenses are tiny — otherwise you will lock away more than you need and starve your cash flow. "
            "Move the money the day a payment lands, ideally into a separate account you do not use for spending. "
            "Review the percentage after each tax filing: if you consistently over-save, lower it slightly; if the bill still bites, raise it. "
            "This is a planning habit, not tax advice — your real liability depends on your country, deductions and other income."
        ),
        "example": (
            "Illustrative: your profit for the month is $6,500 and you set aside 25% for tax. "
            "That is $6,500 × 0.25 = $1,625 into the tax pot, leaving $4,875 you can use. "
            "Over a quarter at the same level, the pot would hold $4,875 ready for the bill."
        ),
        "faqs": [
            (
                "What percentage should I set aside?",
                "It depends on your tax system and income level, but many freelancers start somewhere between 20% and 30% of profit. Look at last year's bill as a share of profit for a grounded starting point. Adjust after each filing rather than guessing forever.",
            ),
            (
                "Should I calculate it on income or profit?",
                "Profit, in most cases, because tax is generally charged on what is left after allowable expenses. Using gross income over-saves when expenses are significant. If your expenses are near zero, the two figures are almost the same anyway.",
            ),
            (
                "Where should I keep the money?",
                "A separate savings account is the simplest answer, ideally one you do not see every day. The separation is the point: money you can see tends to get spent. Some banks let you split incoming payments automatically.",
            ),
            (
                "What if I set aside too much?",
                "That is the good problem to have. After the bill is paid, the surplus can go to savings, equipment or a bonus to yourself. Just lower the percentage a little for next year so cash flow is not squeezed unnecessarily.",
            ),
            (
                "Does this replace an accountant?",
                "No. This is a cash-flow habit that keeps you ready for the bill. An accountant or tax adviser handles what you actually owe, what you can deduct, and any deadlines in your country.",
            ),
        ],
        "related": [
            "freelance-income-calculator",
            "hourly-rate-calculator",
            "late-fee-calculator",
        ],
    },
    {
        "slug": "late-fee-calculator",
        "kind": "latefee",
        "name": "Late fee calculator",
        "category": "Money",
        "title": "Freelance Late Fee Calculator | WorkWorth",
        "description": "Calculate a fair late payment fee from the invoice amount, monthly rate and days overdue, and see the new total to put on a polite payment reminder.",
        "h1": "Freelance late fee calculator",
        "intro": (
            "Late payment is part of freelance life, but it does not have to be free for the client. "
            "This calculator works out a proportionate late fee from the invoice amount, a monthly percentage and how many days overdue the payment is. "
            "Put the new total on a calm, factual reminder and give a fresh due date."
        ),
        "formula": (
            "Late fee = invoice amount × monthly rate × (days overdue ÷ 30). "
            "New total = invoice amount + late fee."
        ),
        "explanation": (
            "A late fee only holds up if it was agreed in advance — in your contract, quote or invoice terms — or if your local law provides for one. "
            "Keep the rate modest and clearly stated; the goal is to encourage payment, not to start a fight over a fee bigger than the work. "
            "Send reminders on a schedule rather than when frustration peaks: a nudge before the due date, one on the day, then firmer notes with the fee applied. "
            "Most late payments are process problems at the client's end, and a clear reminder with the correct total fixes them."
        ),
        "example": (
            "Illustrative: a $2,000 invoice is 20 days overdue and your agreed late fee is 1.5% per month. "
            "The fee is $2,000 × 0.015 × (20 ÷ 30) = $20. "
            "The new total to request is $2,020."
        ),
        "faqs": [
            (
                "Can I charge a late fee if it was not in the contract?",
                "That depends on where you live. Some places give businesses a statutory right to interest on late commercial payments; others rely on what was agreed. Adding a late-fee clause to future contracts and invoices is the reliable fix.",
            ),
            (
                "What late fee rate is reasonable?",
                "Around 1–1.5% per month is a common range in freelance terms, sometimes with a small flat minimum. Check any legal cap in your country before setting yours. A rate that looks punitive can be unenforceable and damages the relationship.",
            ),
            (
                "Should the fee compound?",
                "Simple interest on the original amount is easier to explain and harder to argue with. Compounding adds complexity for very little extra money on typical invoice sizes. This calculator uses the simple method.",
            ),
            (
                "When should I start charging the fee?",
                "From the day after the due date, if that is what your terms say, though many freelancers allow a short grace period. Consistency matters more than strictness. Apply the same policy to everyone and clients learn to pay on time.",
            ),
            (
                "What if the client still does not pay?",
                "Escalate in steps: a firmer reminder, a phone call, pausing further work, then formal options such as a letter before action or small-claims process where available. Keep records of everything. Chasing early and politely resolves most cases long before that point.",
            ),
        ],
        "related": [
            "freelance-invoice-generator",
            "tax-set-aside-calculator",
            "freelance-income-calculator",
        ],
    },
]
