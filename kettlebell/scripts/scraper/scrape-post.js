#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const CHROME_PORT = 9222;
const USER_AGENT = 'KettlebellTracker/1.0 (personal project)';

function getArgs() {
  const args = process.argv.slice(2);
  let postUrl = '';
  let outputFile = '';

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--url' && args[i + 1]) {
      postUrl = args[i + 1];
      i++;
    } else if (args[i] === '--output' && args[i + 1]) {
      outputFile = args[i + 1];
      i++;
    }
  }

  if (!postUrl) {
    console.error('Usage: node scrape-post.js --url <reddit-post-url> [--output <output-file>]');
    process.exit(1);
  }

  return { postUrl, outputFile };
}

async function connectToChrome() {
  console.log(`Connecting to Chrome on port ${CHROME_PORT}...`);

  const browser = await puppeteer.connect({
    browserURL: `http://localhost:${CHROME_PORT}`,
  });

  console.log('Connected to Chrome!');
  return browser;
}

async function scrapePost(postUrl) {
  const browser = await connectToChrome();

  try {
    const pages = await browser.pages();
    const page = pages[0] || (await browser.newPage());

    await page.setUserAgent(USER_AGENT);
    console.log(`Navigating to ${postUrl}...`);

    await page.goto(postUrl, { waitUntil: 'networkidle2', timeout: 30000 });

    await page.waitForSelector('shreddit-post', { timeout: 10000 }).catch(() => {
      console.log('Waiting for post to load...');
      return new Promise((resolve) => setTimeout(resolve, 3000));
    });

    const postData = await page.evaluate(() => {
      const post = document.querySelector('shreddit-post');
      if (!post) return null;

      const title = post.getAttribute('post-title') || '';
      const permalink = post.getAttribute('permalink') || '';
      const created = post.getAttribute('created') || '';
      const postId = post.getAttribute('id') || '';

      const contentSelectors = [
        "[slot='text-body']",
        'shreddit-post-body',
        "[data-testid='post-content']",
        '.post-content',
      ];

      let content = '';
      for (const sel of contentSelectors) {
        const el = post.querySelector(sel);
        if (el) {
          content = el.textContent?.trim() || '';
          break;
        }
      }

      const mediaSelectors = [
        "[slot='post-media']",
        'shreddit-media-gallery',
        "[data-testid='post-media']",
      ];

      let mediaContent = '';
      for (const sel of mediaSelectors) {
        const el = post.querySelector(sel);
        if (el) {
          mediaContent = el.textContent?.trim() || '';
          break;
        }
      }

      return {
        postId,
        title,
        permalink: permalink ? `https://www.reddit.com${permalink}` : '',
        created,
        content: content || mediaContent,
        fullContent: content,
        mediaContent,
      };
    });

    console.log(`Scraped post: ${postData?.title || 'Untitled'}`);
    return postData;
  } finally {
    await browser.disconnect();
  }
}

async function main() {
  const { postUrl, outputFile } = getArgs();

  console.log('=== Reddit Post Scraper ===');
  console.log(`URL: ${postUrl}`);

  const postData = await scrapePost(postUrl);

  if (outputFile) {
    await fs.writeFile(outputFile, JSON.stringify(postData, null, 2));
    console.log(`Saved to ${outputFile}`);
  } else {
    console.log(JSON.stringify(postData, null, 2));
  }
}

main().catch(console.error);
