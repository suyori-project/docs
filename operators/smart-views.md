# Catalogs, SmartViews & Shelves

*Design specification — core server implementation in progress.*

Suyori separates discovery feeds, reusable queries, and screen layouts into three declarative concepts evaluated on the server so every client shows consistent results.

## 1. Catalogs

A Catalog defines a raw source feed—either from an external catalog or recommendation plugin (with cache and stale-while-revalidate settings) or from your local canonical library.

Schema: [`catalog-bundle.schema.json`](https://github.com/suyori-project/contracts/blob/main/schemas/v1/catalog-bundle.schema.json)

## 2. SmartViews

A SmartView is a reusable, typed YAML query (inspired by Navidrome smart playlists) compiled safely to parameterized SQL on the server. It supports boolean filters, library and metadata predicates, relationship-graph traversal (such as finding sequels to shows you completed), weighted scoring, sorting, and deduplication.

SmartViews can be reused across home screens, discovery pages, collections, notifications, and automation.

Example — surfacing released sequels not yet in your library:

```yaml
- id: missed_sequels_anime
  title: "Sequels You Missed"
  domain: anime
  uses: [home, discovery, notification]
  builtin: missed_sequels
  filter:
    all:
      - field: media.domain
        op: eq
        value: anime
      - field: media.release_status
        op: in
        value: [releasing, finished]
      - field: library.in_library
        op: eq
        value: false
      - relation_exists:
          relation_type: prequel
          where:
            field: library.status
            op: eq
            value: completed
```

Schema: [`smart-view-bundle.schema.json`](https://github.com/suyori-project/contracts/blob/main/schemas/v1/smart-view-bundle.schema.json)

## 3. Shelves

A Shelf places a Catalog or SmartView onto a page layout (`home`, `anime_home`, `shows_home`, `movies_home`, `discover`), optionally excluding items already displayed in earlier shelves (such as Continue Watching). Operators control whether individual profiles may pin, hide, or reorder shelves.

Schema and examples: [`shelf-bundle.schema.json`](https://github.com/suyori-project/contracts/blob/main/schemas/v1/shelf-bundle.schema.json) and [`examples/v1`](https://github.com/suyori-project/contracts/tree/main/examples/v1).
