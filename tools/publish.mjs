// Run in a terminal where the GitHub CLI is authenticated as the site owner.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const workspace = fileURLToPath(new URL('../', import.meta.url));
const owner = 'gsasr';
const repository = `${owner}/${owner}.github.io`;
const repoUrl = `https://github.com/${repository}.git`;
const pagesUrl = `https://${owner}.github.io/`;
const gitDirectory = join(workspace, '.portfolio-git');
const gitArgs = existsSync(gitDirectory) ? [`--git-dir=${gitDirectory}`] : [];

function run(binary, args, { required = true } = {}) {
  const result = spawnSync(binary, args, { cwd: workspace, encoding: 'utf8', windowsHide: true });
  if (result.error) throw result.error;
  if (required && result.status !== 0) throw new Error(result.stderr.trim() || `${binary} exited with code ${result.status}`);
  return result;
}

async function publicGet(url) {
  const response = await fetch(url, { headers: { 'User-Agent': 'Vitrine Central setup' }, signal: AbortSignal.timeout(15000) });
  if (![200, 404].includes(response.status)) {
    throw new Error(`Public verification returned HTTP ${response.status} for ${url}`);
  }
  return response;
}

async function publish() {
  const login = run('gh', ['api', 'user', '--jq', '.login']).stdout.trim();
  if (login !== owner) throw new Error(`Authenticate the GitHub CLI as ${owner} before publishing.`);
  const commit = run('git', [...gitArgs, 'rev-parse', 'refs/heads/main']).stdout.trim();
  const [root, repo] = await Promise.all([
    publicGet(pagesUrl),
    publicGet(`https://api.github.com/repos/${repository}`),
  ]);
  if (repo.status === 404) {
    if (root.status !== 404) throw new Error(`An existing site is active at ${pagesUrl}.`);
    run('gh', ['repo', 'create', repository, '--public', '--description', 'Gabriel Santa Rosa · HR leadership and applied AI portfolio']);
    console.log(`Created the public repository https://github.com/${repository}`);
  } else {
    const metadata = await repo.json();
    if (metadata.private || metadata.visibility !== 'public') throw new Error('The destination must be public.');
  }

  const refs = run('git', ['ls-remote', '--heads', repoUrl]).stdout.trim();
  const publishedMain = refs.split('\n').find((line) => line.trim().endsWith('\trefs/heads/main'))?.trim().split('\t')[0];
  if (publishedMain !== commit) {
    const fromOurHistory = publishedMain && run('git', [
      ...gitArgs, 'merge-base', '--is-ancestor', publishedMain, commit,
    ], { required: false }).status === 0;
    if (!fromOurHistory && (refs || root.status !== 404)) {
      throw new Error('The remote already contains work. Review its history before publishing.');
    }
    run('git', [
      ...gitArgs, '-c', 'credential.helper=', '-c', 'credential.helper=!gh auth git-credential',
      'push', repoUrl, 'refs/heads/main:refs/heads/main',
    ]);
    console.log(`Pushed main at ${commit}`);
  }

  const pages = `repos/${repository}/pages`;
  const config = run('gh', ['api', pages], { required: false });
  if (config.status === 0) {
    const current = JSON.parse(config.stdout);
    const defaultLegacy = current.build_type === 'legacy' && !current.cname
      && current.source?.branch === 'main' && current.source?.path === '/';
    if (defaultLegacy) {
      run('gh', ['api', '--method', 'PUT', pages, '-f', 'build_type=workflow']);
      console.log('Switched the default branch-based Pages source to GitHub Actions.');
    } else if (current.build_type !== 'workflow') {
      throw new Error('The repository already has a different Pages source.');
    }
  } else {
    if (!config.stderr.includes('HTTP 404')) throw new Error(config.stderr.trim());
    run('gh', ['api', '--method', 'POST', pages, '-f', 'build_type=workflow', '--jq', '.html_url']);
    console.log('Enabled GitHub Actions as the Pages source.');
  }

  const dispatch = ['workflow', 'run', 'pages.yml', '--repo', repository, '--ref', 'main'];
  for (let attempt = 0; attempt < 5; attempt += 1) {
    const work = run('gh', dispatch, { required: false });
    if (work.status === 0) {
      console.log(work.stdout.trim() || `Deployment queued for ${pagesUrl}`);
      return;
    }
    if (!work.stderr.includes('HTTP 404') || attempt === 4) throw new Error(work.stderr.trim());
    await delay(5000);
  }
}

publish().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
