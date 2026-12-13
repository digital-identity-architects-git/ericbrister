# Entity schema for ericbrister.com

`entity-schema.jsonld` is a fill-in-the-blanks JSON-LD graph that describes
you, your site, your company and your services as linked entities:

| Node | `@id` | What it says |
| --- | --- | --- |
| WebSite | `https://ericbrister.com/#website` | The site, published by you |
| ProfilePage | `https://ericbrister.com/#webpage` | The home page is *about* you |
| Person | `https://ericbrister.com/#person` | You: bio, job, skills, education, profiles |
| Organization | `https://digital-identity-architects.com/#organization` | Digital Identity Architects |
| Service ×2 | `https://ericbrister.com/#service-…` | What you offer, and who it's for |

The Person `@id` matches the one your WordPress theme already prints, so
Google treats them as **one entity**, not two.

## 1. Fill it in

1. Replace every `"FILL_IN: …"` value with the real one, keeping the quotes.
2. If you don't have a value for an optional line, **delete the whole line**
   (and the comma before it if it was the last item). Never publish a
   `FILL_IN` placeholder.
3. Keep facts identical to what's on your page and on LinkedIn. Google
   ignores or distrusts markup that disagrees with the visible page.
4. `sameAs` matters most for entity SEO: list every profile that is
   unmistakably you.

When you're done, search the file for `FILL_IN`. There should be no matches.

## 2. Validate it

Paste the finished JSON into both of these:

- https://validator.schema.org/ (checks the schema itself)
- https://search.google.com/test/rich-results (checks what Google reads)

## 3. Add it to the site

The live site is WordPress. SiteGround Security has turned off theme file
editing, so the simplest route is the free **WPCode** plugin:

1. **Plugins → Add New**, search "WPCode", then **Install** and **Activate**.
2. **Code Snippets → + Add Snippet → Add Your Custom Code → HTML Snippet**.
3. Title it "Entity schema" and paste this into the code box, with your
   finished JSON in the middle:

   ```html
   <script type="application/ld+json">
   { …your finished JSON… }
   </script>
   ```

4. Under **Insertion**, choose **Auto Insert** and location
   **Site Wide Header**.
5. Under **Smart Conditional Logic**, turn it on and choose
   **Show** when **Page type → Is front page**, because the ProfilePage
   node describes the home page only.
6. Switch the snippet to **Active** and **Save**.
7. Open the home page, view the source, and search for `ld+json`. Then run
   https://ericbrister.com/ through the Rich Results Test.

### The theme's existing Person block

The theme already prints a small Person block with the same `@id`, so the
two merge. Its values must match yours, though, especially the email. If
you change anything it also states (email, job title, `sameAs`), remove the
theme's block so there's one source of truth. That needs theme file editing,
which SiteGround Security currently blocks.
