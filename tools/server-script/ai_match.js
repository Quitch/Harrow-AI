// Headless AI match: loads /download/match.json (written by tools/play.py), then runs the stock
// landing -> playing states as a lobby would. Prints AIM lines for tools/play.py to parse.
var console = require('console');
var main = require('main');
var content_manager = require('content_manager');
var sim_utils = require('sim_utils');
var utils = require('utils');
var _ = require('thirdparty/lodash');

function say(tag, obj) { console.log('AIM ' + tag + ' ' + JSON.stringify(obj)); }

function worth(m, i) {
    var costs = m.costs || {};
    return _.reduce(counts()[i], function (a, n, spec) { return a + n * (costs[spec] || 0); }, 0);
}
var alive = [{}, {}], lost = [{}, {}];
function track() {
    _.forEach(_.range(sim.armies.length), function (i) {
        var now = {};
        _.forEach(sim.armies[i].unitsOfAnyType(['Mobile', 'Structure']), function (u) { if (!u.dead) { now[u.id] = u.spec; } });
        _.forOwn(alive[i], function (spec, id) { if (!now[id]) { lost[i][spec] = (lost[i][spec] || 0) + 1; } });
        alive[i] = now;
    });
}
function counts() {
    return _.map(_.range(sim.armies.length), function (i) {
        var out = {};
        _.forEach(sim.armies[i].unitsOfAnyType(['Mobile', 'Structure']), function (u) { if (!u.dead) { out[u.spec] = (out[u.spec] || 0) + 1; } });
        return out;
    });
}

// a new unit falls to the ground along its own "up", so with no turn one meant for the south lands at the mirrored place in the north
function upright(at) {
    var height = Math.hypot(at[0], at[1], at[2]);
    var x = -at[1] / height, y = at[0] / height, w = 1 + at[2] / height;
    var size = Math.hypot(x, y, w);
    return size < 1e-6 ? [1, 0, 0, 0] : [x / size, y / size, 0, w / size];
}

function drop(units) {   // [army, spec, position], all on the first planet
    _.forEach(units, function (u) {
        // a later build throws on a refused unit, and the rest should still land
        try { sim.units.push({ army: sim.armies[u[0]], spec: u[1], planet: sim.planets[0], position: u[2], orientation: upright(u[2]) }); }
        catch (e) { say('refused', { spec: u[1], reason: String(e) }); }
    });
}

function describe(o) {
    var names = {};
    for (var p = o; p && p !== Object.prototype; p = Object.getPrototypeOf(p)) {
        Object.getOwnPropertyNames(p).forEach(function (n) { var t; try { t = typeof o[n]; } catch (e) { t = 'throws'; } names[n] = t; });
    }
    return names;
}

exports.url = 'coui://ui/main/game/live_game/live_game.html';
exports.enter = function () {
    content_manager.setRequiredContent(['PAExpansion1']);
    server.maxClients = 0;
    file.load('/download/match.json', function (data) {
        var cfg = JSON.parse(data);
        var r = sim_utils.validateSystemConfig(cfg.game.system);
        if (_.isString(r)) { say('fatal', r); server.exit(); return; }
        r.then(function () {
            utils.pushCallback(sim.planets, 'onReady', function (next) { sim.create(); return next; });
            utils.pushCallback(sim, 'onReady', function (next) {
                sim.onReady.pop();
                say('ready', { t: sim.time });
                main.setState(main.states.landing, _.omit(cfg, 'match'));
                watch(cfg.match);
                return next;
            });
            sim.shutdown(false);
            sim.systemName = cfg.game.system.name;
            sim.planets = cfg.game.system.planets;
        });
    });
};

function start(m, t) {
    if (m.speed) { sim.speed = m.speed; }
    say('start', { t: t });
    if (!m.describe) { return; }
    say('unit', describe(sim.units[0]));
    say('army', describe(sim.armies[0]));
    say('sim', describe(sim));
    say('stats', sim.armies[0].stats);
}

function sample(m, state, t) {
    state.nextSample = Math.floor(t / m.sample + 1) * m.sample;
    say('sample', { t: Math.round(t), units: counts(), lost: lost, stats: _.map(_.range(sim.armies.length), function (i) { return sim.armies[i].stats; }) });
}

// 1 when the first army is worth m.adj times the second, -1 when it's the other way round, or 0
function ahead(m, worths) {
    if (worths[0] > m.adj * worths[1]) { return 1; }
    return worths[1] > m.adj * worths[0] ? -1 : 0;
}

// Ends the game for the side that's behind at four checks in a row. state.lead counts them, below 0 for the second army.
function adjudge(m, state, t, dead) {
    state.lastAdj = t;
    var worths = [worth(m, 0) + 1, worth(m, 1) + 1], side = ahead(m, worths);
    var again = side !== 0 && (side > 0) === (state.lead > 0);
    state.lead = again ? state.lead + side : side;
    if (Math.abs(state.lead) < 4) { return dead; }
    say('adjudged', { t: Math.round(t), w: worths });
    return state.lead > 0 ? [false, true] : [true, false];
}

// now and then an AI never gives its Commander an order, and such a game says nothing about either side
function stuck(m, t, dead) {
    if (!m.starts || t <= 150 || t >= 200) { return []; }
    return _.map(_.range(sim.armies.length), function (i) { return !!m.starts[i] && !dead[i] && _.size(alive[i]) < 2; });
}

function finish(state, tag, content) {
    state.over = true;
    say(tag, content);
    setTimeout(function () { server.exit(); }, 200);
}

function check(m, state) {
    if (!state.described && sim.units.length < sim.armies.length) { return; }
    var t = sim.time - state.t0;   // the check that finds the start keeps the time from before it
    if (!state.described) {
        state.described = true;
        state.t0 = t;
        start(m, t);
    }
    var dropping = m.drops && !state.dropped && t >= m.drops.at;
    if (dropping) { state.dropped = true; drop(m.drops.units); }
    track();
    var beaten = state.dropped && t > m.drops.at + 20 && _.some(alive, function (a) { return _.size(a) < 2; });   // only its Commander is left
    var dead = _.map(_.range(sim.armies.length), function (i) { return !!sim.armies[i].defeated; });
    if (dropping || beaten || t >= state.nextSample) { sample(m, state, t); }   // duel.py reads what landed, and what is left, from the samples
    if (m.adj && t > 600 && !_.some(dead) && t >= state.lastAdj + 30) { dead = adjudge(m, state, t, dead); }
    var still = stuck(m, t, dead);
    if (_.some(still)) { finish(state, 'stuck', { t: Math.round(t), armies: still }); }
    else if (beaten || _.some(dead) || t >= m.draw) { finish(state, 'result', { t: Math.round(t), defeated: dead, units: counts() }); }
}

function watch(m) {
    var state = { described: false, over: false, dropped: false, t0: 0, nextSample: 0, lastAdj: 0, lead: 0 };
    setInterval(function () { if (!state.over) { check(m, state); } }, 500);
}
