import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { publishedPosts } from '../../posts';
import { site } from '../../site.config';

export async function GET(context: APIContext) {
  const posts = await publishedPosts();
  return rss({
    title: `${site.name} Resources`,
    description: 'Guides for Black professionals and skilled newcomers building a career in Canada.',
    site: context.site ?? site.url,
    items: posts.map((post) => ({
      title: post.data.title,
      description: post.data.description,
      pubDate: post.data.date,
      link: `/resources/${post.id}/`,
    })),
  });
}
