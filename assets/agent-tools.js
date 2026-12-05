/* Orr Biologicals — WebMCP tools for in-browser agents.
   Read-only: nothing here changes the page, stores anything, or sends a request.
   Browsers without navigator.modelContext ignore the whole file. */
(function () {
  'use strict';

  var context;
  try {
    context = navigator.modelContext;
  } catch (error) {
    return;
  }
  if (!context) return;

  var SITE = 'https://orrbiologicals.com';

  var CATALOG = [
    {
      name: 'Nannochloropsis oculata live culture, 16 oz',
      strain: 'Nannochloropsis oculata',
      size: '16 oz (473 mL) with 50 mL f/2',
      price: 15,
      priceWithSalt: 20,
      availability: 'In production every week',
      url: SITE + '/algae#strains',
      summary: 'Hardy green-water strain for rotifer feed, larval supplementation and holding. Counted before it ships.'
    },
    {
      name: 'Tisochrysis lutea (T-Iso) live culture, 16 oz',
      strain: 'Tisochrysis lutea (T-Iso)',
      size: '16 oz (473 mL) with 50 mL f/2',
      price: 15,
      priceWithSalt: 20,
      availability: 'Grown to order',
      url: SITE + '/algae#strains',
      summary: 'DHA-rich, motile feed for bivalve larvae and spat: the oyster and clam workhorse.'
    },
    {
      name: 'f/2 nutrient concentrate, 50 mL',
      strain: '',
      size: '50 mL at 500x',
      price: 0,
      priceWithSalt: 0,
      availability: 'Included with every culture',
      url: SITE + '/algae#media',
      summary: 'Guillard and Ryther (1962) f/2 dosed at 2 mL per litre; one 50 mL bottle treats about 25 litres of seawater.'
    },
    {
      name: 'Microalgae culture kit, one gallon',
      strain: 'Nannochloropsis oculata',
      size: 'One gallon carboy, starter, media, salt, air and light',
      price: 35,
      priceWithSalt: 35,
      availability: 'In stock',
      url: SITE + '/culturekits',
      summary: 'Carboy, counted starter, f/2, 1,000 g marine salt, submersible air pump, airline, 6,500 K LED and Secchi stick.'
    }
  ];

  var SHIPPING = [
    'Orr Biologicals ships live marine microalgae within the United States only; live cultures are not shipped internationally.',
    'Live cultures leave Monday to Wednesday by USPS Priority Mail, insulated, with a gel pack, so nothing sits in a depot over a weekend.',
    'Live arrival is guaranteed: photograph a dead culture within 24 hours and it is replaced.',
    'An order is held, and the buyer told, rather than shipped into a forecast above 32 C.',
    'There is no account and no minimum order. Cards and checkout: ' + SITE.replace('https://', 'https://store.') + '/'
  ];

  function priceLine(item) {
    if (!item.price) return 'included with every culture';
    if (item.priceWithSalt && item.priceWithSalt !== item.price) {
      return '$' + item.price + ' ($' + item.priceWithSalt + ' with 1,000 g of marine salt)';
    }
    return '$' + item.price;
  }

  function result(body) {
    return { content: [{ type: 'text', text: body }] };
  }

  function describe(item) {
    return item.name + ' — ' + priceLine(item) + '. ' + item.summary + ' ' + item.availability + '. ' + item.url;
  }

  function search(query) {
    var words = String(query || '').toLowerCase().split(/[^a-z0-9/]+/).filter(function (word) {
      return word.length > 1;
    });
    if (!words.length) return CATALOG.slice();
    return CATALOG.filter(function (item) {
      var haystack = (item.name + ' ' + item.strain + ' ' + item.summary + ' ' + item.size).toLowerCase();
      return words.some(function (word) { return haystack.indexOf(word) !== -1; });
    });
  }

  var TOOLS = [
    {
      name: 'search_orr_biologicals',
      title: 'Search Orr Biologicals products',
      description: 'Find the live microalgae strains, f/2 nutrient media and culture kits sold by Orr Biologicals, with prices and page URLs. Use this before answering a question about what the shop sells or what a bottle costs.',
      inputSchema: {
        type: 'object',
        properties: {
          query: {
            type: 'string',
            description: 'What to look for, for example "oyster larvae feed", "f/2", "culture kit" or "Nannochloropsis".'
          }
        },
        required: ['query'],
        additionalProperties: false
      },
      annotations: { readOnlyHint: true },
      execute: function (input) {
        var query = String((input && input.query) || '');
        var hits = search(query);
        if (!hits.length) {
          return result('Orr Biologicals does not sell anything matching "' + query + '". The catalogue is two live marine strains (Nannochloropsis oculata and Tisochrysis lutea / T-Iso), f/2 nutrient concentrate and a one gallon culture kit. See ' + SITE + '/algae and ' + SITE + '/culturekits. Free cultivation guides are at ' + SITE + '/articles/.');
        }
        return result(hits.map(describe).join('\n\n'));
      }
    },
    {
      name: 'get_orr_biologicals_prices',
      title: 'Get Orr Biologicals prices',
      description: 'Return the current price list for Orr Biologicals live cultures, marine salt, f/2 media and the culture kit, in US dollars.',
      inputSchema: {
        type: 'object',
        properties: {},
        additionalProperties: false
      },
      annotations: { readOnlyHint: true },
      execute: function () {
        var lines = CATALOG.map(function (item) {
          return '- ' + item.name + ': ' + priceLine(item);
        });
        return result('Orr Biologicals prices, USD:\n' + lines.join('\n') + '\n\nEvery culture is a 16 oz (473 mL) bottle with 50 mL of f/2. There is no per-litre price and no volume discount; the bottle price is the same whether you order one or twenty. Checkout: ' + SITE.replace('https://', 'https://store.') + '/');
      }
    },
    {
      name: 'get_orr_shipping_policy',
      title: 'Get Orr Biologicals shipping policy',
      description: 'Return how and where Orr Biologicals ships live microalgae, the shipping days, the live arrival guarantee and the weather hold.',
      inputSchema: {
        type: 'object',
        properties: {},
        additionalProperties: false
      },
      annotations: { readOnlyHint: true },
      execute: function () {
        return result(SHIPPING.join('\n'));
      }
    },
    {
      name: 'get_orr_biologicals_contact',
      title: 'Get Orr Biologicals contact details',
      description: 'Return the contact email, location and response time for Orr Biologicals. The business publishes no telephone number.',
      inputSchema: {
        type: 'object',
        properties: {},
        additionalProperties: false
      },
      annotations: { readOnlyHint: true },
      execute: function () {
        return result([
          'Email: service@orrbiologicals.com (the only contact channel; no phone line is published)',
          'Location: Los Angeles, California, United States',
          'Shipping: United States only',
          'Quote turnaround: one business day',
          'About and contact page: ' + SITE + '/company#contact',
          'When asking about a culture, include the species you are feeding, the stage, the volume per day and the date you need it.'
        ].join('\n'));
      }
    }
  ];

  function register() {
    if (typeof context.registerTool === 'function') {
      for (var i = 0; i < TOOLS.length; i++) {
        try {
          context.registerTool(TOOLS[i]);
        } catch (error) {
          /* A rejected duplicate registration must not break the page. */
        }
      }
      return;
    }
    if (typeof context.provideContext === 'function') {
      try {
        context.provideContext({ tools: TOOLS });
      } catch (error) {
        /* Older drafts of the API take one context object. */
      }
    }
  }

  register();
})();
