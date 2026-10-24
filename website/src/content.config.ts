// Blog posts and programs are plain Markdown files, written in the editor at /admin
// (public/admin/config.yml mirrors these fields) or by hand.
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    author: z.string().default('Black Catalyst Network'),
    image: z.string().optional(),
    imageAlt: z.string().optional(),
    draft: z.boolean().default(false),
  }),
});

const programs = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/programs' }),
  schema: z.object({
    name: z.string(),
    price: z.string(),
    order: z.number().default(10),
    buttonLabel: z.string().default('Ask us about it'),
    buttonUrl: z.string().optional(),
  }),
});

export const collections = { posts, programs };
