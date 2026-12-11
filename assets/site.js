const filters = document.querySelector('#filters');
const query = document.querySelector('#query');
const category = document.querySelector('#category');
const result = document.querySelector('#result');
const cards = [...document.querySelectorAll('[data-category]')];
const channel = document.querySelector('[data-channel]');
const channelUrl = channel.href;
const params = new URLSearchParams(location.search);
if ([...category.options].some(option => option.value === params.get('category'))) {
  category.value = params.get('category');
}
query.value = params.get('q') || '';
function filterVideos() {
  const term = query.value.trim().toLowerCase();
  let count = 0;
  for (const card of cards) {
    card.hidden = Boolean((category.value && card.dataset.category !== category.value) ||
      !card.textContent.toLowerCase().includes(term));
    if (!card.hidden) count++;
  }
  const topic = [category.value, query.value.trim()].filter(Boolean).join(' ');
  result.textContent = count ? count + (count === 1 ? ' video' : ' videos') :
    topic ? 'No videos listed here for “' + topic + '”.' : 'Explore ClashNFarm’s videos on YouTube.';
  channel.href = topic ? channelUrl + '/search?query=' + encodeURIComponent(topic) : channelUrl;
  channel.textContent = topic ? 'Search ClashNFarm on YouTube for “' + topic + '”' : 'Browse the YouTube channel';
  const url = new URL(location.href);
  for (const [key, value] of [['category', category.value], ['q', query.value.trim()]]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, '', url);

}
filters.hidden = false;
query.addEventListener('input', filterVideos);
category.addEventListener('change', filterVideos);
filterVideos();
