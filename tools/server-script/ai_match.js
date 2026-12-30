// Headless AI match: loads /download/match.json (written by tools/play.py), then runs the stock
// landing -> playing states as a lobby would. Prints AIM lines for tools/play.py to parse.
var console = require('console');
var main = require('main');
var content_manager = require('content_manager');
var sim_utils = require('sim_utils');
var utils = require('utils');
var _ = require('thirdparty/lodash');

function say(tag, obj) { console.log('AIM ' + tag + ' ' + JSON.stringify(obj)); }

var lead = 0;
function worth(m, i) { return _.reduce(counts()[i], function (a, n, spec) { return a + n * ((m.costs || {})[spec] || 0); }, 0); }
var alive = [{}, {}], lost = [{}, {}];
function track() {
    _.forEach(_.range(sim.armies.length), function (i) {
        var now = {};
        _.forEach(sim.armies[i].unitsOfAnyType(['Mobile', 'Structure']), function (u) { if (!u.dead) now[u.id] = u.spec; });
        _.forOwn(alive[i], function (spec, id) { if (!now[id]) lost[i][spec] = (lost[i][spec] || 0) + 1; });
        alive[i] = now;
    });
}
function counts() {
    return _.map(_.range(sim.armies.length), function (i) {
        var out = {};
        _.forEach(sim.armies[i].unitsOfAnyType(['Mobile', 'Structure']), function (u) { if (!u.dead) out[u.spec] = (out[u.spec] || 0) + 1; });
        return out;
    });
}

// a new unit falls to the ground along its own "up", so with no turn one meant for the south lands at the mirrored place in the north
function upright(at) {
    var height = Math.sqrt(at[0] * at[0] + at[1] * at[1] + at[2] * at[2]);
    var x = -at[1] / height, y = at[0] / height, w = 1 + at[2] / height;
    var size = Math.sqrt(x * x + y * y + w * w);
    return size < 1e-6 ? [1, 0, 0, 0] : [x / size, y / size, 0, w / size];
}

function drop(units) {   // [army, spec, position], all on the first planet
    _.forEach(units, function (u) {
        // from PA #2494 on, a refused unit throws, and the rest should still land
        try { sim.units.push({ army: sim.armies[u[0]], spec: u[1], planet: sim.planets[0], position: u[2], orientation: upright(u[2]) }); }
        catch (e) { say('refused', { spec: u[1], reason: String(e) }); }
    });
}

function describe(o) {
    var names = {};
    for (var p = o; p && p !== Object.prototype; p = Object.getPrototypeOf(p))
        Object.getOwnPropertyNames(p).forEach(function (n) { var t; try { t = typeof o[n]; } catch (e) { t = 'throws'; } names[n] = t; });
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

function watch(m) {
        var described = false, nextSample = 0, over = false, dropped = false, t0 = 0, lastAdj = 0;
    setInterval(function () {
        if (over) return;
        if (!described && sim.units.length < sim.armies.length) return;
        var t = sim.time - t0;
        if (!described && sim.units.length >= sim.armies.length) {
            described = true; t0 = t; if (m.speed) sim.speed = m.speed; say('start', { t: t });
            if (m.describe) {
                say('unit', describe(sim.units[0])); say('army', describe(sim.armies[0])); say('sim', describe(sim));
                say('stats', sim.armies[0].stats);
            }
        }
        var dropping = described && m.drops && !dropped && t >= m.drops.at;
        if (dropping) { dropped = true; drop(m.drops.units); }
        if (described) track();
        var beaten = dropped && t > m.drops.at + 20 && _.some(alive, function (a) { return _.size(a) < 2; });   // only its Commander is left
        var dead = _.map(_.range(sim.armies.length), function (i) { return !!sim.armies[i].defeated; });
        if (dropping || beaten || t >= nextSample) {   // duel.py reads what landed, and what is left, from the samples
            nextSample = Math.floor(t / m.sample + 1) * m.sample;
            say('sample', { t: Math.round(t), units: counts(), lost: lost, stats: _.map(_.range(sim.armies.length), function (i) { return sim.armies[i].stats; }) });
        }
        if (m.adj && t > 600 && !_.some(dead) && t >= lastAdj + 30) {
            lastAdj = t; var w0 = worth(m, 0) + 1, w1 = worth(m, 1) + 1, s = w0 > m.adj * w1 ? 1 : w1 > m.adj * w0 ? -1 : 0;
            lead = s === 0 ? 0 : (s > 0) === (lead > 0) ? lead + s : s;
            if (Math.abs(lead) >= 4) { say('adjudged', { t: Math.round(t), w: [w0, w1] }); dead = lead > 0 ? [false, true] : [true, false]; }
        }
        // now and then an AI never gives its Commander an order, and such a game says nothing about either side
        if (m.starts && t > 150 && t < 200) {
            var still = _.map(_.range(sim.armies.length), function (i) { return !!m.starts[i] && !dead[i] && _.size(alive[i]) < 2; });
            if (_.some(still)) {
                over = true;
                say('stuck', { t: Math.round(t), armies: still });
                setTimeout(function () { server.exit(); }, 200);
                return;
            }
        }
        if (beaten || _.some(dead) || t >= m.draw) {
            over = true;
            say('result', { t: Math.round(t), defeated: dead, units: counts() });
            setTimeout(function () { server.exit(); }, 200);
        }
    }, 500);
}
