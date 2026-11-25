# Diagnose by symptom

## First screen or first use of a feature is late

For a Largest Contentful Paint (LCP) image, identify the actual element. On one cold-load timeline,
mark HTML first byte, image request start and finish, and element paint. If the first byte is late,
inspect the document request. If the image request starts well after the HTML arrives, check discovery
and priority. For a long transfer, check the selected image and its size. For a long gap *after*
download, inspect styles, visibility and main-thread work before paint.
[LCP phases](https://web.dev/articles/optimize-lcp)

For a slow feature, inspect the initial bundle, the initiating request for each dependency and the
work needed for the first usable view. Overlap requests when their inputs are independent. After
deferring a module, measure both initial load and first click to usable content.
[Network initiators and timings](https://developer.chrome.com/docs/devtools/network/reference)
and [webpack code splitting](https://webpack.js.org/guides/code-splitting/)

## Typing, clicking or search results lag

Trace one interaction from input to handler start, through its callbacks, then to the next paint.
Work already on the main thread delays handler start. Time in the handler points to its own work.
If callbacks finish quickly, inspect the work before the frame appears. Consider event delegation
when listener setup or dispatch shows up as a cost. [Interaction phases](https://web.dev/articles/optimize-inp)

For search, also time the last input to visible results for that query, including debounce, network
and rendering. The next paint may only echo the keystroke. Deliver two responses in reverse order
and check which results remain visible for the current input. [Response races](https://react.dev/reference/react/useEffect#fetching-data-with-effects)

## Scrolling, a long list or animation stutters

Record slow frames at a representative row count. Separate time sorting/filtering the full dataset
from mounted DOM size, repeated Layout after DOM writes, and Paint during movement. Windowing rows
can reduce layout work while the same full-array sort still runs on each update.
[Layout costs](https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing)
and [list virtualization](https://web.dev/articles/virtualize-long-lists-react-window)

After windowing, move keyboard focus from the last mounted row to the next logical row and activate
it. After applying CSS containment, inspect focus rings and popovers near the containment boundary.
[CSS containment effects](https://www.w3.org/TR/css-contain-2/)

## A React update is expensive or an early click on server HTML is missed

Profile the slow update. Find the state owner, which props or context values changed, and which
consumers took time to render. Local input state can often stay with its owner. A memoized component
still updates when a context it reads changes. Check the installed compiler configuration before
adding manual memoization. Verify affected consumers still receive new values.
[React Profiler](https://react.dev/reference/react/Profiler) and [memo](https://react.dev/reference/react/memo)

For server-rendered UI, record when the control appears, when the client code loads and when a click
first produces the expected result. With a delayed client bundle, try an early click and check that
the intended action completes once. [React hydration](https://react.dev/reference/react-dom/client/hydrateRoot)

## The tab slows down after repeated use

Repeat one open/use/close cycle, returning to the same resting state each time. Compare allocation
activity during the action with live objects after collection at equivalent points. Frequent
allocation and collection can cause pauses even with a stable live heap. If closed views accumulate,
follow a retaining path to the listener, timer or cache that keeps them alive. After cleanup, repeat
the cycles and check the reopened view still responds once per action.
[Memory diagnosis](https://developer.chrome.com/docs/devtools/memory-problems) and
[heap snapshot retainers](https://developer.chrome.com/docs/devtools/memory-problems/heap-snapshots)

## Repeat visits, one region or offline use are slow

Compare the same URL and version across cold and repeat visits or the affected regions. Inspect
request and response headers, transferred bytes, timing and response source. A local cache hit can
avoid a round trip. A network 304 still waits for validation and reuses the stored body. On a
network 200, check whether the body transferred again. Check service-worker responses separately.
Give the delivery owner these observations when CDN, compression or offline policy is involved.
After a cache change, check freshness on version or account switch and exercise the agreed
offline/reconnect behavior where applicable. [HTTP validation](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.3)
and [service worker lifecycle](https://web.dev/articles/service-worker-lifecycle)

## One computation or graphics operation dominates

Use a profile to identify the expensive operation on representative input. For a Worker or Wasm
experiment, measure responsiveness and time to a usable result, including startup, data copying
or transfer and rendering the output. Compare result values or frames with the original path.
[Off-main-thread tradeoffs](https://web.dev/articles/off-main-thread) and
[Wasm compilation and instantiation](https://www.w3.org/TR/wasm-web-api-2/)
