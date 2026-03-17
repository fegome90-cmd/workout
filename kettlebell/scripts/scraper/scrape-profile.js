#!/usr/bin/env node

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const DEFAULT_PROFILE_URL = 'https://www.reddit.com/u/ImportantDig1191/';
const CHROME_PORT = 9222;
const OUTPUT_FILE = path.join(__dirname, '../data/raw-posts.json');
const CACHE_FILE = path.join(__dirname, 'cache.json');

const USER_AGENT = 'KettlebellTracker/1.0 (personal project)';

function getArgs() {
  const args = process.argv.slice(2);
  let profileUrl = DEFAULT_PROFILE_URL;
  let outputFile = OUTPUT_FILE;

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--url' && args[i + 1]) {
      profileUrl = args[i + 1];
      i++;
    } else if (args[i] === '--output' && args[i + 1]) {
      outputFile = args[i + 1];
      i++;
    }
  }

  return { profileUrl, outputFile };
}

async function loadCache() {
  try {
    const data = await fs.readFile(CACHE_FILE, 'utf-8');
    return JSON.parse(data);
  } catch {
    return { processedUrls: [] };
  }
}

async function saveCache(cache) {
  await fs.writeFile(CACHE_FILE, JSON.stringify(cache, null, 2));
}

async function connectToChrome() {
  console.log(`Connecting to Chrome on port ${CHROME_PORT}...`);

  const browser = await puppeteer.connect({
    browserURL: `http://localhost:${CHROME_PORT}`,
  });

  console.log('Connected to Chrome!');
  return browser;
}

async function scrapeProfile(profileUrl) {
  const browser = await connectToChrome();

  try {
    const pages = await browser.pages();
    const page = pages[0] || (await browser.newPage());

    await page.setUserAgent(USER_AGENT);
    console.log(`Navigating to ${profileUrl}...`);

    await page.goto(profileUrl, { waitUntil: 'networkidle2', timeout: 30000 });

    await page.waitForSelector('shreddit-post', { timeout: 10000 }).catch(() => {
      console.log('Waiting for posts...');
      return new Promise((resolve) => setTimeout(resolve, 3000));
    });

    console.log('Scrolling to load more posts...');
    for (let i = 0; i < 5; i++) {
      await page.evaluate(() => window.scrollBy(0, 1000));
      const delay = 2000 + Math.random() * 1000;
      await new Promise((resolve) => setTimeout(resolve, delay));
    }

    const posts = await page.evaluate(() => {
      const postElements = document.querySelectorAll('shreddit-post');
      return Array.from(postElements)
        .map((post) => {
          const title = post.getAttribute('post-title') || '';
          const permalink = post.getAttribute('permalink') || '';
          const created = post.getAttribute('created') || '';
          const postId = post.getAttribute('id') || '';

          const contentEl =
            post.querySelector("[slot='post-media']") || post.querySelector('p') || post;
          const content = contentEl?.textContent?.trim() || '';

          return {
            postId,
            title,
            permalink: permalink ? `https://www.reddit.com${permalink}` : '',
            created,
            content,
          };
        })
        .filter((p) => p.permalink);
    });

    console.log(`Found ${posts.length} posts!`);
    return posts;
  } finally {
    await browser.disconnect();
  }
}

async function main() {
  const { profileUrl, outputFile } = getArgs();

  console.log('=== Reddit Profile Scraper ===');
  console.log(`Profile: ${profileUrl}`);
  console.log(`Output: ${outputFile}`);

  const cache = await loadCache();
  const posts = await scrapeProfile(profileUrl);
  const newPosts = posts.filter((p) => !cache.processedUrls.includes(p.permalink));

  console.log(`Total posts: ${posts.length}`);
  console.log(`New posts: ${newPosts.length}`);

  const outputDir = path.dirname(outputFile);
  await fs.mkdir(outputDir, { recursive: true });

  let existingData = [];
  try {
    const existingContent = await fs.readFile(outputFile, 'utf-8');
    existingData = JSON.parse(existingContent);
  } catch {
    // No existing file
  }

  const allPosts = [...existingData, ...newPosts];
  await fs.writeFile(outputFile, JSON.stringify(allPosts, null, 2));

  for (const post of newPosts) {
    cache.processedUrls.push(post.permalink);
  }
  await saveCache(cache);

  console.log(`Saved ${newPosts.length} new posts to ${outputFile}`);
}

main().catch(console.error);
