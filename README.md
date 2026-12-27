# Ayush Gaire

Computer science student at Southwest Minnesota State University (B.S. expected May 2028) who builds full-stack web apps.<br>
**Looking for a Summer 2027 software engineering internship.** If you only open one project, open [NepalBuddy](#1-nepalbuddy).

[Email](mailto:aayushgairay143@gmail.com) · [LinkedIn](https://www.linkedin.com/in/ayush-gaire-131612345/) · [ayushgaire.com](https://www.ayushgaire.com/) · Marshall, Minnesota, open to relocating

<img src="assets/still-life.jpg" width="100%" alt="A path-traced still life on a dark slate desk: a folded trek map of the Ghorepani Poon Hill route (NepalBuddy), a kitchen poster with a QR code for posting today's curry, in Japanese (Namaste Kalika), and a printed bank statement with its header row highlighted (Know Your Finance).">

<sub>Each project starts from something real: a trek map, a poster on a kitchen wall, a bank's CSV export. Rendered in 3D with Mitsuba. The scene is in <a href="render/">render/</a>.</sub>

## Selected work

### 1. NepalBuddy

<a href="https://nepalbuddy.com/"><img src="assets/case-nepalbuddy.jpg" width="440" alt="Close-up of the folded trek map: the dashed route climbs from Nayapul through Tikhedhunga, Ulleri and Ghorepani to Poon Hill at 3,210 m."></a>

**Problem.** Planning a trip to Nepal means piecing together treks, permits, stays and transport from scattered sources.<br>
**What I owned.** I'm the primary developer, working with a small Codyza team. I built destination search, multi-day journeys on a map, the trip planner, and the Supabase data model and its security. I wrote [90 of the repo's 92 pull requests](https://github.com/ayushgaire/nepalbuddy/pulls?q=is%3Apr+author%3Aayushgaire).<br>
**Proof.** [PR #83](https://github.com/ayushgaire/nepalbuddy/pull/83) serves every photo as AVIF with a JPEG fallback. Home page images dropped from 1,119 KB to 678 KB, about 39% smaller, measured on a production build in Chromium. [This migration](https://github.com/ayushgaire/nepalbuddy/blob/main/supabase/migrations/20261226210000_submit_inquiry_abuse_hardening.sql) caps input sizes and rate-limits the public booking-request function by user and by provider, so rotating email addresses can't flood a business inbox.<br>
**See it.** [nepalbuddy.com](https://nepalbuddy.com/) · [source](https://github.com/ayushgaire/nepalbuddy)

### 2. Namaste Kalika

<a href="https://www.namastekalika.com/"><img src="assets/case-namaste-kalika.jpg" width="440" alt="Close-up of the kitchen poster on a wooden stand. It reads Namaste Kalika, Miyazaki main branch, Set today's curry, with a QR code and three steps in Japanese."></a>

**Problem.** A two-branch Indian restaurant in Miyazaki and Kanoya, Japan, needed one site in Japanese and English, and the kitchen needed a way to post the day's curry in the middle of a shift.<br>
**What I owned.** All of it, solo: the bilingual pages for both branches, the menus, the staff admin and the database.<br>
**Proof.** The poster in the kitchen carries a random 256-bit token tied to one branch. Staff scan it to publish today's curry without signing in. Printing a new poster revokes the old code, and a unique constraint allows one publication per branch per day.<br>
**See it.** [namastekalika.com](https://www.namastekalika.com/) · The source is private, and I'm happy to walk through it.

### 3. Know Your Finance (team project)

<a href="https://github.com/rayamajhianirudra-droid/KnowYourFinance/pulls?q=is%3Apr+author%3Aayushgaire+is%3Amerged"><img src="assets/case-know-your-finance.jpg" width="440" alt="Close-up of a printed bank statement named statement_nov.csv. The header cells Posted Date, Description, Debit and Credit are highlighted, and a highlighter rests on the page."></a>

**Problem.** Bank statement CSVs put their columns in different orders, which breaks a simple importer and hides where the money goes.<br>
**What I owned.** A student team builds this app in a teammate's repository with Spring Boot and React. [14 of my pull requests](https://github.com/rayamajhianirudra-droid/KnowYourFinance/pulls?q=is%3Apr+author%3Aayushgaire+is%3Amerged) are merged there, including CSV export of filtered transactions ([#37](https://github.com/rayamajhianirudra-droid/KnowYourFinance/pull/37)), monthly budgets and alerts ([#38](https://github.com/rayamajhianirudra-droid/KnowYourFinance/pull/38)) and email verification ([#70](https://github.com/rayamajhianirudra-droid/KnowYourFinance/pull/70)).<br>
**Proof.** [#46](https://github.com/rayamajhianirudra-droid/KnowYourFinance/pull/46) has the importer read the header row and match columns like "Posted Date", "Debit" and "Credit" by name. A file with headers it doesn't recognise still loads with the old fixed layout ([the commit](https://github.com/ayushgaire/KnowYourFinance/commit/338213b9fe1d4f2f5355412fd2e652cfcbf940d4)).<br>
**See it.** [my fork](https://github.com/ayushgaire/KnowYourFinance) · [the team's repository](https://github.com/rayamajhianirudra-droid/KnowYourFinance)

## Now

- **Codyza**, founder, May 2026 to now. A volunteer tech community: its site lists 99 builders and 83 shipped projects as of December 2026, run through a 90-day project and bounty program. NepalBuddy's team comes from here. [codyza.com](https://codyza.com)
- **Marshall Area YMCA**, website and marketing intern, October 2026 to now. I keep the public site's programs, job postings and events current.
- **American Red Cross**, information and planning volunteer in southwest Minnesota, May 2026 to now.

## Background

| Place | What I did there | Language |
| --- | --- | --- |
| Nepal | Grew up | Nepali |
| Kagoshima, Japan | High school, 2020 to 2024. First place in canoeing at the prefectural level | Japanese, JLPT N3 |
| Marshall, Minnesota | B.S. Computer Science at SMSU, expected May 2028 | English |

**What I build with most:** TypeScript, React, Next.js, Node.js, PostgreSQL and Supabase, deployed on Vercel.<br>
**Also:** Java and Spring Boot, Python, SQL, Git and GitHub Actions.

## Contact

Email is the fastest way to reach me: [aayushgairay143@gmail.com](mailto:aayushgairay143@gmail.com)<br>
[LinkedIn](https://www.linkedin.com/in/ayush-gaire-131612345/) · [ayushgaire.com](https://www.ayushgaire.com/) · [codyza.com](https://codyza.com)

<sub>Last updated December 2026.</sub>
