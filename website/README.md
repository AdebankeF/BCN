# BCN website (candidate WordPress replacement)

A fast static site for blackcatalystnetwork.ca, built with Astro. WordPress stays live until Banks decides to switch.

Pages: Home · Our Story · Programs & Pricing · For Employers · Resources (blog) · Contact. The header's "Career app" button goes to careers.blackcatalystnetwork.ca.

## Writing a blog post (no code)
1. Go to `blackcatalystnetwork.ca/admin` and log in with GitHub.
2. **Resources → New Post.** Fill in the title, a one-line summary, the date and the post. Add a cover image if you like.
3. **Save**, then set the status to **Ready** and click **Publish**. The site rebuilds itself in about a minute.

"Hide from the site" keeps a post as a draft. **Programs & Pricing** is in the editor too, so you can change prices and descriptions there.

You can also ask Claude Code: "write a Resources post about…", "fix the typo in…", "add a page for…".

## Links to fill in
`src/site.config.ts` holds the booking link (Google Calendar Appointment Schedule), the Kit newsletter form, the Stripe Payment Link for the $200 USD Accelerator and social links. An empty link hides its button or falls back to an email to info@.

## Run it
Needs Node 22.23.4 or newer (Node 24 works). Versions are pinned exactly (`.npmrc` has `save-exact`). To upgrade: `npm install astro@<version>`, run `npm test`, then merge.
```
cd website
npm install
npm run dev        # http://localhost:4321
npm test           # builds, then checks the locked rules
```
To try the editor locally, run `npx decap-server` next to `npm run dev` and open http://localhost:4321/admin/.

`npm test` fails the build if a page shows the admin phone, "5,000", Buy Social, Calendly, WhatsApp, co-founder wording, "Olamide", Western Financial, a licence number, sponsorship claims or a BCN Talent fee amount. It also fails if the 90-day guarantee shows up anywhere except the BCN Talent section, or if any internal link is broken. Add a rule to `tests/site.test.mjs` whenever CLAUDE.md gains one.

## Going live (Banks, one-time setup)
1. In Netlify, add a new site from the `AdebankeF/BCN` GitHub repo with **Base directory** set to `website`. `netlify.toml` covers the rest.
2. Turn on the editor's login: Netlify → Site configuration → Access & security → OAuth → Install provider → GitHub (with a GitHub OAuth app whose callback is `https://api.netlify.com/auth/done`).
3. Check the Netlify preview address. When you're happy, point the domain at Netlify in Namecheap DNS. Leave `careers.` pointing at the career app server.
4. Recreate any WordPress pages or posts worth keeping. Export them via WordPress → Tools → Export and give the file to Claude Code.

WooCommerce goes away. Accelerator payments move to the Stripe Payment Link in `site.config.ts`.
