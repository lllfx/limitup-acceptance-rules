// 单票单日「涨停价买方队列带」导出：读 bin_data(orders/deals/snapshots.bin)，按交易所序号
// 逐笔重建逐订单剩余量，只在涨停价买队列相关事件上写行，并写一行当日摘要。
// 挂单延迟、排队与成交判定都留给 Python；本工具不注入任何订单。
//
// 协议：Recap docs/limitup/LIMIT_TAPE_FORMAT_20261114.md（r2：X 行；r3：首封要求卖一量为 0）。本仓库说明见 docs/limit_tape_format.md。
// 编码：价格=Wind 原始 ×10000 整数，数量=股，时间=HHMMSSmmm。
//
//   <out-dir>/<code6>.tape.csv.gz   seq,time,kind,order_seq,qty,aggr,order_rest,limit_bid_qty,ask1_px,ask1_qty
//     A 买单以涨停价进入订单簿（含以涨停价主动吃单的买单：先写 A，其主动成交写 aggr=B 的 F）
//     F 成交价 == 涨停价的成交（aggr 沿用 BS标志；集合竞价撮合填 S）
//     C 撤掉涨停价队列中的买单（含交易所对已写 A 的市价单剩余的即时撤销）
//     X 集合竞价以低于涨停价的价格成交，消耗了涨停价队列中的买单（aggr=S）
//   行按 seq 严格递增；每行之后 limit_bid_qty == 带子里所有买单最新 order_rest 之和。
//
// 用法:
//   limit_tape_dump --data-root <bin_root> --date 20230103 --code 000032 [--ts-code 000032.SZ] \
//                   --upper-wind 221700 --pre-close-wind 201500 --out-dir <tape_root>/20230103

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

#include <zlib.h>

#include "backtest_core/bin_replay.h"

namespace {
using backtest::MappedFile;
using backtest::PqDealRow;
using backtest::PqOrderRow;
using backtest::PqSnapshotRow;

constexpr int64_t kPxScale = 100;  // bin 价格(×100) → Wind 原始(×10000)

inline bool is_continuous(int64_t t) {
    return (t >= 93000000 && t < 113000000) || (t >= 130000000 && t < 145700000);
}
inline bool in_seal_window(int64_t t) { return t >= 93000000 && t < 145700000; }  // 协议：首封判定时段
inline int64_t to_ms(int64_t t) {  // HHMMSSmmm → 当日毫秒
    const int64_t hh = t / 10000000, mm = (t / 100000) % 100, ss = (t / 1000) % 100, ms = t % 1000;
    return ((hh * 60 + mm) * 60 + ss) * 1000 + ms;
}

struct Ord {
    int64_t px{0};    // ×100；0 = 价格未知（不入价位表）
    int64_t qty{0};   // 原始委托量
    int64_t rest{0};  // 当前剩余
    char side{'B'};
    int8_t type{2};   // 1 市价 2 限价 3 本方最优
    bool in_book{false};
    bool on_tape{false};  // 已写 A 行（在涨停价队列里）
};

struct Book {
    std::unordered_map<int64_t, Ord> orders;
    std::map<int64_t, int64_t, std::greater<int64_t>> bids;  // px → qty
    std::map<int64_t, int64_t> asks;

    void level_add(char side, int64_t px, int64_t q) {
        if (px <= 0 || q == 0) return;
        if (side == 'B') { if ((bids[px] += q) <= 0) bids.erase(px); }
        else             { if ((asks[px] += q) <= 0) asks.erase(px); }
    }
    int64_t best_bid() const { return bids.empty() ? 0 : bids.begin()->first; }
    int64_t best_ask() const { return asks.empty() ? 0 : asks.begin()->first; }
    int64_t bid_qty_at(int64_t px) const { auto it = bids.find(px); return it == bids.end() ? 0 : it->second; }
    int64_t ask_qty_at(int64_t px) const { auto it = asks.find(px); return it == asks.end() ? 0 : it->second; }
    int64_t ask1_qty() const { return asks.empty() ? 0 : asks.begin()->second; }
    Ord *find(int64_t id) { auto it = orders.find(id); return it == orders.end() ? nullptr : &it->second; }
    // 订单剩余量减少 q（成交/撤单）；若在簿同步价位表。
    void reduce(Ord &o, int64_t q) {
        const int64_t d = std::min(q, std::max<int64_t>(o.rest, 0));
        o.rest -= q;
        if (o.in_book) level_add(o.side, o.px, -d);
        if (o.rest <= 0) o.in_book = false;
    }
    // 价位 → 委托号索引（懒清理：已出簿/价格不符的条目在遍历时剔除）。交叉簿判定只看被交叉的价位，
    // 避免每次扫描全天全部委托（20241008 这类全市场涨停日原先近似平方复杂度）。
    std::unordered_map<int64_t, std::vector<int64_t>> bid_ids, ask_ids;
    void enter_book(int64_t id, Ord &o) {  // 调用方保证 !o.in_book
        o.in_book = true;
        level_add(o.side, o.px, o.rest);
        (o.side == 'B' ? bid_ids : ask_ids)[o.px].push_back(id);
    }
    void rest_in_book(int64_t id, Ord &o) {
        if (o.in_book) return;
        if (o.rest > 0 && o.px > 0) enter_book(id, o);
    }
};

// 首封前窗口特征用的精简事件流
enum EvType : uint8_t { kAggrBuy, kAggrSell, kNewBuy, kBuyCancel };
struct Ev { int64_t ms; int64_t seq; int64_t qty; uint8_t type; };
struct Merged { int64_t seq; int64_t time; bool is_order; size_t idx; };
struct AskHist { int64_t ms; int64_t seq; int64_t qty; };
struct CumTrade { int64_t seq; int64_t qty; int64_t px; };
}  // namespace

int main(int argc, char **argv) {
    std::string data_root, date, code, ts_code, out_dir;
    int64_t upper_w = 0, pre_close_w = 0;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto next = [&]() -> const char * { return (i + 1 < argc) ? argv[++i] : ""; };
        if (a == "--data-root") data_root = next();
        else if (a == "--date") date = next();
        else if (a == "--code") code = next();
        else if (a == "--ts-code") ts_code = next();
        else if (a == "--upper-wind") upper_w = std::atoll(next());
        else if (a == "--pre-close-wind") pre_close_w = std::atoll(next());
        else if (a == "--out-dir") out_dir = next();
        else { std::cerr << "unknown arg: " << a << '\n'; return 2; }
    }
    if (data_root.empty() || date.empty() || code.empty() || out_dir.empty() || upper_w <= 0) {
        std::cerr << "need --data-root --date --code --upper-wind --out-dir [--pre-close-wind --ts-code]\n";
        return 2;
    }
    if (ts_code.empty()) ts_code = code + ".SZ";
    if (upper_w % kPxScale != 0) { std::cerr << "upper-wind not on 0.01 grid: " << upper_w << '\n'; return 2; }
    const int64_t upper = upper_w / kPxScale;

    const std::filesystem::path dir = std::filesystem::path(data_root) / date / (code + ".SZ");
    for (const char *f : {"orders.bin", "deals.bin", "snapshots.bin"}) {
        if (!std::filesystem::exists(dir / f)) { std::cerr << "missing " << (dir / f).string() << '\n'; return 1; }
    }
    MappedFile of, df, sf;
    of.open((dir / "orders.bin").string());
    df.open((dir / "deals.bin").string());
    sf.open((dir / "snapshots.bin").string());
    const auto *orders = static_cast<const PqOrderRow *>(of.base);
    const auto *deals = static_cast<const PqDealRow *>(df.base);
    const auto *snaps = static_cast<const PqSnapshotRow *>(sf.base);
    const size_t n_orders = of.size / sizeof(PqOrderRow);
    const size_t n_deals = df.size / sizeof(PqDealRow);
    const size_t n_snaps = sf.size / sizeof(PqSnapshotRow);

    // 严格按交易所序号归并（深交所委托/成交共用频道序号，互不重叠）
    std::vector<Merged> ev;
    ev.reserve(n_orders + n_deals);
    for (size_t i = 0; i < n_orders; ++i) ev.push_back({orders[i].BizIndex, orders[i].OrderTime, true, i});
    for (size_t i = 0; i < n_deals; ++i) ev.push_back({deals[i].BizIndex, deals[i].DealTime, false, i});
    std::stable_sort(ev.begin(), ev.end(), [](const Merged &a, const Merged &b) { return a.seq < b.seq; });
    int64_t dup_seq = 0, time_regress = 0;
    for (size_t i = 1; i < ev.size(); ++i) {
        if (ev[i].seq == ev[i - 1].seq) ++dup_seq;
        if (ev[i].time < ev[i - 1].time) ++time_regress;
    }

    std::filesystem::create_directories(out_dir);
    const std::string tape_path = (std::filesystem::path(out_dir) / (code + ".tape.csv.gz")).string();
    const std::string day_path = (std::filesystem::path(out_dir) / (code + ".day.csv")).string();
    const std::string tape_tmp = tape_path + ".tmp", day_tmp = day_path + ".tmp";
    gzFile gz = gzopen(tape_tmp.c_str(), "wb6");
    if (!gz) { std::cerr << "cannot open " << tape_tmp << '\n'; return 1; }
    gzputs(gz, "seq,time,kind,order_seq,qty,aggr,order_rest,limit_bid_qty,ask1_px,ask1_qty\n");

    Book book;
    book.orders.reserve(n_orders * 2 + 16);
    int64_t n_A = 0, n_F = 0, n_C = 0, n_X = 0, n_trades = 0, n_cancels = 0;
    int64_t unknown_ref = 0, unknown_px_rest = 0, ref_without_a = 0;
    int64_t seal_seq = 0, seal_time = 0, book_seal_seq = 0, book_seal_time = 0;
    int64_t last_row_seq = INT64_MIN, row_seq_regress = 0;
    char line[256];
    auto write_row = [&](int64_t seq, int64_t time, char kind, int64_t oseq, int64_t qty, char aggr,
                         int64_t orest) {
        const char aggr_s[2] = {aggr, 0};
        const int64_t lbq = book.bid_qty_at(upper);
        const int n = std::snprintf(line, sizeof line, "%lld,%lld,%c,%lld,%lld,%s,%lld,%lld,%lld,%lld\n",
                                    (long long)seq, (long long)time, kind, (long long)oseq, (long long)qty,
                                    aggr ? aggr_s : "", (long long)orest, (long long)lbq,
                                    (long long)(book.best_ask() * kPxScale), (long long)book.ask1_qty());
        gzwrite(gz, line, n);
        if (std::getenv("LIMIT_TAPE_DEBUG")) std::fprintf(stderr, "[tape-row] %.*s", n, line);
        if (seq <= last_row_seq) ++row_seq_regress;
        last_row_seq = seq;
        switch (kind) { case 'A': ++n_A; break; case 'F': ++n_F; break; case 'C': ++n_C; break; default: ++n_X; }
        // 协议 r3 首封：连续竞价时段内第一条处理后 limit_bid_qty>0 且 ask1_qty==0 的带子行。
        // 涨停价之上不可能有卖单，卖方簿为空即无可成交卖单。主动买单吃光最后一笔卖单并留下剩余时，
        // 它的 A 行写于第一笔涨停价成交之前（卖方尚未清空），首封自然落在它最后那条 F 行。
        if (seal_seq == 0 && in_seal_window(time) && lbq > 0 && book.ask1_qty() == 0) {
            seal_seq = seq; seal_time = time;
        }
    };
    // 买单进入涨停价队列：入簿（若尚未）并写 A（order_rest = 此刻剩余）
    auto enter_queue = [&](int64_t id, int64_t time, Ord &o) {
        o.px = upper;
        if (!o.in_book) book.enter_book(id, o);
        o.on_tape = true;
        write_row(id, time, 'A', id, o.qty, 0, o.rest);
    };

    // 当日状态
    std::vector<Ev> fev;
    fev.reserve(ev.size());
    std::vector<AskHist> ask_hist;  // 涨停价卖量的变化轨迹（首封前窗口起点取值用）
    int64_t last_ask_at_upper = -1;
    int64_t open_px = 0, close_px = 0, high_px = 0;
    int64_t touch_seq = 0, touch_time = 0;
    int64_t limit_trade_qty = 0;
    std::vector<CumTrade> trades_log;
    trades_log.reserve(n_deals);

    // 交叉簿处理（基于全天前瞻证据）：连续竞价中一笔主动单的即时成交结束后，若它仍与对手簿交叉，说明
    // 交叉双方至少一方的记录在 Wind 中丢失（交易所必然会撮合）。证据：之后仍被成交/撤单引用的委托必然存在。
    //   1. 被交叉的对手单若之后再无引用、且不在带子上 → 视为幽灵单删除（不写任何带子行）。
    //   2. 仍交叉（对手单有后续引用或已在带子上）且新委托之后无引用、尚未写 A → 新委托视为幽灵单，不入簿。
    //   3. 其余情形无法判定，保持原状并计数 crossed_unrepaired。
    std::unordered_map<int64_t, int64_t> last_ref;  // 委托号 → 引用它的最后一笔成交/撤单的序号
    last_ref.reserve(n_orders + 16);
    for (size_t i = 0; i < n_deals; ++i) {
        for (int64_t id : {(int64_t)deals[i].BuyID, (int64_t)deals[i].SellID}) {
            if (id <= 0) continue;
            int64_t &v = last_ref[id];
            v = std::max<int64_t>(v, deals[i].BizIndex);
        }
    }
    int64_t cur_seq = 0;  // 最近处理完的事件序号
    auto has_future_ref = [&](int64_t id) { auto it = last_ref.find(id); return it != last_ref.end() && it->second > cur_seq; };
    int64_t ghost_dropped_orders = 0, ghost_dropped_qty = 0, ghost_new_dropped = 0, crossed_unrepaired = 0;
    const bool dbg = std::getenv("LIMIT_TAPE_DEBUG") != nullptr;
    // 返回 true 表示新委托应视为幽灵单（不入簿）
    auto resolve_cross = [&](int64_t nid, const Ord &n) -> bool {
        if (n.rest <= 0) return false;  // 已全部成交：不挂簿，谈不上交叉
        const bool any = n.side == 'B' ? (book.best_ask() > 0 && book.best_ask() <= n.px)
                                       : (book.best_bid() > 0 && book.best_bid() >= n.px);
        if (!any) return false;
        bool opp_left = false;
        const char opp = n.side == 'B' ? 'S' : 'B';
        std::vector<int64_t> levels;  // 被交叉的对手价位（先收集：删单会改动价位表）
        if (n.side == 'B') { for (auto &lv : book.asks) { if (lv.first > n.px) break; levels.push_back(lv.first); } }
        else               { for (auto &lv : book.bids) { if (lv.first < n.px) break; levels.push_back(lv.first); } }
        auto &index = n.side == 'B' ? book.ask_ids : book.bid_ids;
        for (int64_t px : levels) {
            auto it = index.find(px);
            if (it == index.end()) continue;
            std::vector<int64_t> &ids = it->second;
            size_t keep = 0;
            for (size_t k = 0; k < ids.size(); ++k) {
                const int64_t id = ids[k];
                Ord *xp = book.find(id);
                if (!xp || !xp->in_book || xp->rest <= 0 || xp->side != opp || xp->px != px) continue;  // 懒清理
                Ord &x = *xp;
                if (!x.on_tape && !has_future_ref(id)) {
                    if (dbg) std::fprintf(stderr, "ghost drop resting id=%lld side=%c px=%lld rest=%lld by=%lld\n",
                                          (long long)id, x.side, (long long)x.px, (long long)x.rest, (long long)nid);
                    ++ghost_dropped_orders; ghost_dropped_qty += x.rest;
                    book.level_add(x.side, x.px, -x.rest);
                    x.rest = 0; x.in_book = false;
                } else {
                    opp_left = true;
                    ids[keep++] = id;
                }
            }
            ids.resize(keep);
        }
        if (!opp_left) return false;
        if (!n.on_tape && !has_future_ref(nid)) {
            if (dbg) std::fprintf(stderr, "ghost drop new id=%lld side=%c px=%lld rest=%lld\n", (long long)nid, n.side,
                                  (long long)n.px, (long long)n.rest);
            ++ghost_new_dropped;
            return true;
        }
        ++crossed_unrepaired;
        return false;
    };

    // 主动阶段：连续竞价中与对手价交叉的委托，紧随其后、以它为主动方的成交都归它
    bool pend = false;
    int64_t pend_id = 0, pend_time = 0, pend_fill_px = 0;
    auto finalize_pending = [&]() {
        if (!pend) return;
        pend = false;
        Ord *o = book.find(pend_id);
        if (!o) return;
        if (dbg)
            std::fprintf(stderr, "[finalize] aggressive id=%lld side=%c rest=%lld px=%lld -> rests now (before seq>%lld)\n",
                         (long long)pend_id, o->side, (long long)o->rest, (long long)o->px, (long long)cur_seq);
        if (o->on_tape) { resolve_cross(pend_id, *o); return; }  // 已以涨停价进入队列（A 已写）
        if (o->type == 1) o->px = pend_fill_px;                   // 市价剩余按即时成交价转限价（对手方最优）
        if (o->rest <= 0) return;
        if (o->px <= 0) { ++unknown_px_rest; return; }
        if (resolve_cross(pend_id, *o)) { ghost_dropped_qty += o->rest; o->rest = 0; return; }
        if (o->side == 'B' && o->px == upper) enter_queue(pend_id, pend_time, *o);
        else book.rest_in_book(pend_id, *o);
    };

    // 对账：3 秒快照 vs 重建盘口（仅连续竞价时段）。快照量在 bin 里是 float32，比较前把重建值也转 float。
    //   strict  : 取 time<=TickTime 的全部事件之后的状态
    //   tolerant: TickTime±kTolMs 内任一事件后的状态匹配即算（Wind 快照时间戳相对逐笔有 0~1s 偏移）
    constexpr int64_t kTolMs = 1000;
    auto f32eq = [](float snap_v, int64_t mine) { return snap_v == (float)mine; };
    auto top_eq = [&](const PqSnapshotRow &s) {
        const int64_t mb = book.best_bid(), ma = book.best_ask();
        return s.BidPrice1 == mb && s.AskPrice1 == ma && f32eq(s.BidVolume1, mb ? book.bids.begin()->second : 0) &&
               f32eq(s.AskVolume1, book.ask1_qty());
    };
    auto lim_eq = [&](const PqSnapshotRow &s) { return f32eq(s.BidVolume1, book.bid_qty_at(upper)); };
    std::vector<size_t> cont_snaps;
    for (size_t i = 0; i < n_snaps; ++i) if (is_continuous(snaps[i].TickTime)) cont_snaps.push_back(i);
    std::vector<uint8_t> tol_top(cont_snaps.size(), 0), tol_lim(cont_snaps.size(), 0);
    int64_t snap_cmp = 0, snap_ok = 0, lsnap_cmp = 0, lsnap_ok = 0;
    size_t sp = 0, act_lo = 0, act_hi = 0;
    auto reconcile_until = [&](int64_t t_next) {
        while (sp < cont_snaps.size() && snaps[cont_snaps[sp]].TickTime < t_next) {
            const PqSnapshotRow &s = snaps[cont_snaps[sp++]];
            ++snap_cmp;
            if (top_eq(s)) ++snap_ok;
            if (s.BidPrice1 == upper) { ++lsnap_cmp; if (lim_eq(s)) ++lsnap_ok; }
        }
    };
    auto tol_eval = [&]() {
        for (size_t k = act_lo; k < act_hi; ++k) {
            const PqSnapshotRow &s = snaps[cont_snaps[k]];
            if (!tol_top[k] && top_eq(s)) tol_top[k] = 1;
            if (!tol_lim[k] && s.BidPrice1 == upper && lim_eq(s)) tol_lim[k] = 1;
        }
    };
    auto tol_advance = [&](int64_t t_next_ms) {
        while (act_lo < act_hi && to_ms(snaps[cont_snaps[act_lo]].TickTime) + kTolMs < t_next_ms) ++act_lo;
        bool added = false;
        while (act_hi < cont_snaps.size() && to_ms(snaps[cont_snaps[act_hi]].TickTime) - kTolMs <= t_next_ms) {
            ++act_hi; added = true;
        }
        if (act_lo < act_hi && added) tol_eval();
    };

    for (const Merged &m : ev) {
        tol_eval();
        if (sp < cont_snaps.size() && snaps[cont_snaps[sp]].TickTime < m.time) {
            finalize_pending();
            reconcile_until(m.time);
        }
        tol_advance(to_ms(m.time));

        if (m.is_order) {
            const PqOrderRow &r = orders[m.idx];
            const int64_t t = r.OrderTime;
            const char side = r.OrderType >= 10 ? 'S' : 'B';
            const int8_t type = (int8_t)(r.OrderType % 10);
            const int64_t qty = (int64_t)std::llround(r.Volume);
            finalize_pending();
            Ord o;
            o.qty = o.rest = qty; o.side = side; o.type = type;
            if (type == 3) o.px = side == 'B' ? book.best_bid() : book.best_ask();
            else if (type == 2) o.px = r.Price;
            else o.px = 0;
            bool crossing = false;
            if (is_continuous(t)) {
                if (type == 1) crossing = true;
                else if (type == 2) {
                    crossing = side == 'B' ? (book.best_ask() > 0 && o.px >= book.best_ask())
                                           : (book.best_bid() > 0 && o.px <= book.best_bid());
                }
            } else if (type == 1) {
                o.px = r.Price;  // 竞价时段市价单极少，按 Wind 给出的价格入簿
            }
            Ord &slot = (book.orders[r.BizIndex] = o);
            if (side == 'B') fev.push_back({to_ms(t), r.BizIndex, qty, kNewBuy});
            if (crossing) {
                pend = true; pend_id = r.BizIndex; pend_time = t; pend_fill_px = 0;
            } else if (slot.px <= 0) {
                ++unknown_px_rest;
            } else if (side == 'B' && slot.px == upper) {
                enter_queue(r.BizIndex, t, slot);
            } else {
                book.rest_in_book(r.BizIndex, slot);
            }
        } else {
            const PqDealRow &d = deals[m.idx];
            const int64_t t = d.DealTime, q = (int64_t)std::llround(d.Volume);
            if (d.Side < 0) {  // 撤单：-1 买撤，-11 卖撤
                ++n_cancels;
                const bool buy = d.Side == -1;
                const int64_t id = buy ? d.BuyID : d.SellID;
                if (pend && id == pend_id) pend = false;  // 主动阶段内的撤单＝交易所对剩余的即时撤销
                else finalize_pending();
                Ord *o = book.find(id);
                if (!o) {
                    ++unknown_ref;
                } else {
                    const bool queued = o->on_tape && o->rest > 0;
                    book.reduce(*o, q);
                    if (buy) fev.push_back({to_ms(t), d.BizIndex, q, kBuyCancel});
                    if (queued) write_row(d.BizIndex, t, 'C', id, q, 0, o->rest);
                }
            } else {
                ++n_trades;
                const bool auction = !is_continuous(t);
                const char aggr = auction ? 'S' : (d.Side == 1 ? 'S' : 'B');
                if (pend) {
                    Ord *po = book.find(pend_id);
                    const bool belongs = !auction && po && ((po->side == 'B' && d.BuyID == pend_id) ||
                                                            (po->side == 'S' && d.SellID == pend_id));
                    if (!belongs) {
                        finalize_pending();
                    } else {
                        pend_fill_px = d.Price;
                        // 买单以涨停价主动成交：先写 A（剩余为此刻剩余），再写 aggr=B 的 F
                        if (po->side == 'B' && d.Price == upper && !po->on_tape) enter_queue(pend_id, pend_time, *po);
                    }
                }
                Ord *bo = book.find(d.BuyID);
                Ord *so = book.find(d.SellID);
                if (!bo || !so) ++unknown_ref;
                const bool buy_queued = bo && bo->on_tape;
                if (bo) book.reduce(*bo, q);
                if (so) book.reduce(*so, q);
                if (auction && open_px == 0 && t < 93000000) open_px = d.Price;
                close_px = d.Price;
                high_px = std::max<int64_t>(high_px, d.Price);
                trades_log.push_back({d.BizIndex, q, d.Price});
                if (!auction) fev.push_back({to_ms(t), d.BizIndex, q, aggr == 'B' ? kAggrBuy : kAggrSell});
                if (d.Price == upper) {
                    limit_trade_qty += q;
                    if (touch_seq == 0) { touch_seq = d.BizIndex; touch_time = t; }
                    if (!buy_queued) ++ref_without_a;
                    write_row(d.BizIndex, t, 'F', d.BuyID, q, aggr, bo ? bo->rest : -1);
                } else if (buy_queued) {
                    // 涨停价队列中的买单以更低价成交：只可能是集合竞价撮合
                    write_row(d.BizIndex, t, 'X', d.BuyID, q, 'S', bo->rest);
                }
            }
        }
        cur_seq = m.seq;
        // 诊断：任一事件（不限带子行）处理后即满足 r3 首封条件的最早时刻；与 first_seal 的差即"卖方被非带子事件清空"的识别滞后
        if (book_seal_seq == 0 && in_seal_window(m.time) && book.bid_qty_at(upper) > 0 && book.ask1_qty() == 0) {
            book_seal_seq = m.seq; book_seal_time = m.time;
        }
        const int64_t a = book.ask_qty_at(upper);
        if (a != last_ask_at_upper) {
            last_ask_at_upper = a;
            ask_hist.push_back({to_ms(m.time), m.seq, a});
        }
    }
    finalize_pending();
    tol_eval();
    reconcile_until(INT64_MAX);
    tol_advance(INT64_MAX / 2);
    int64_t tsnap_ok = 0, tlsnap_ok = 0;
    for (size_t k = 0; k < cont_snaps.size(); ++k) { tsnap_ok += tol_top[k]; tlsnap_ok += tol_lim[k]; }
    const int64_t eod_limit_bid_qty = book.bid_qty_at(upper);

    if (gzclose(gz) != Z_OK) { std::cerr << "gzclose failed\n"; return 1; }

    // 首封前特征：只用 seq < first_seal_seq 的事件；窗口 (seal_ms - w, seal_ms]，按自然时钟不扣午休
    static const int kWins[] = {1, 5, 30, 300};
    int64_t pre_vol = 0, pre_vol_upper = 0;
    double pre_amount = 0.0;
    struct WinAgg { int64_t buy_aggr, sell_aggr, buy_order, buy_cxl, ask_upper; };
    WinAgg wa[4]{};
    if (seal_seq > 0) {
        for (const CumTrade &c : trades_log) {
            if (c.seq >= seal_seq) continue;
            pre_vol += c.qty;
            pre_amount += (double)c.px / 100.0 * (double)c.qty;  // 元
            if (c.px == upper) pre_vol_upper += c.qty;
        }
        const int64_t seal_ms = to_ms(seal_time);
        for (const Ev &e : fev) {
            if (e.seq >= seal_seq) continue;
            for (int w = 0; w < 4; ++w) {
                if (e.ms <= seal_ms - kWins[w] * 1000LL) continue;
                WinAgg &a = wa[w];
                switch (e.type) {
                    case kAggrBuy: a.buy_aggr += e.qty; break;
                    case kAggrSell: a.sell_aggr += e.qty; break;
                    case kNewBuy: a.buy_order += e.qty; break;
                    case kBuyCancel: a.buy_cxl += e.qty; break;
                }
            }
        }
        for (int w = 0; w < 4; ++w) {  // 窗口起点时刻（含该时刻全部事件）的涨停价卖量
            const int64_t start = seal_ms - kWins[w] * 1000LL;
            int64_t v = 0;
            for (const AskHist &h : ask_hist) {
                if (h.ms > start || h.seq >= seal_seq) break;
                v = h.qty;
            }
            wa[w].ask_upper = v;
        }
    }

    FILE *out = std::fopen(day_tmp.c_str(), "w");
    if (!out) { std::cerr << "cannot open " << day_tmp << '\n'; return 1; }
    std::string hdr =
        "trade_date,ts_code,code6,upper,pre_close,open_px,close_px,high_px,open_at_limit,close_at_limit,"
        "first_touch_seq,first_touch_time,first_seal_seq,first_seal_time,pre_vol,pre_amount,pre_vol_at_upper";
    for (const char *w : {"1s", "5s", "30s", "300s"})
        for (const char *f : {"buy_aggr_vol_", "sell_aggr_vol_", "buy_order_qty_", "buy_cancel_qty_", "ask_qty_at_upper_"})
            hdr += std::string(",") + f + w;
    hdr += ",book_seal_seq,book_seal_time,eod_limit_bid_qty,limit_trade_qty,n_orders,n_trades,n_cancels,n_events,n_tape_A,n_tape_F,n_tape_C,"
           "n_tape_X,ref_without_a,unknown_ref,unknown_px_rest,dup_seq,time_regress,row_seq_regress,"
           "ghost_dropped_orders,ghost_dropped_qty,ghost_new_dropped,crossed_unrepaired,"
           "snap_compared,snap_matched,snap_match_rate,limit_snap_compared,limit_snap_matched,limit_snap_match_rate,"
           "snap_match_rate_tol1s,limit_snap_match_rate_tol1s\n";
    std::fputs(hdr.c_str(), out);
    std::fprintf(out, "%s,%s,%s,%lld,%lld,%lld,%lld,%lld,%d,%d,%lld,%lld,%lld,%lld,%lld,%.2f,%lld", date.c_str(),
                 ts_code.c_str(), code.c_str(), (long long)upper_w, (long long)pre_close_w,
                 (long long)(open_px * kPxScale), (long long)(close_px * kPxScale), (long long)(high_px * kPxScale),
                 (open_px == upper) ? 1 : 0, (close_px == upper) ? 1 : 0, (long long)touch_seq,
                 (long long)touch_time, (long long)seal_seq, (long long)seal_time, (long long)pre_vol, pre_amount,
                 (long long)pre_vol_upper);
    for (int w = 0; w < 4; ++w) {
        const WinAgg &a = wa[w];
        std::fprintf(out, ",%lld,%lld,%lld,%lld,%lld", (long long)a.buy_aggr, (long long)a.sell_aggr,
                     (long long)a.buy_order, (long long)a.buy_cxl, (long long)a.ask_upper);
    }
    auto rate = [](int64_t ok, int64_t n) { return n ? (double)ok / (double)n : NAN; };
    std::fprintf(out,
                 ",%lld,%lld,%lld,%lld,%zu,%lld,%lld,%zu,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,"
                 "%lld,%lld,%lld,%.6f,%lld,%lld,%.6f,%.6f,%.6f\n",
                 (long long)book_seal_seq, (long long)book_seal_time, (long long)eod_limit_bid_qty,
                 (long long)limit_trade_qty, n_orders, (long long)n_trades,
                 (long long)n_cancels, ev.size(), (long long)n_A, (long long)n_F, (long long)n_C, (long long)n_X,
                 (long long)ref_without_a, (long long)unknown_ref, (long long)unknown_px_rest, (long long)dup_seq,
                 (long long)time_regress, (long long)row_seq_regress, (long long)ghost_dropped_orders,
                 (long long)ghost_dropped_qty, (long long)ghost_new_dropped, (long long)crossed_unrepaired, (long long)snap_cmp, (long long)snap_ok,
                 rate(snap_ok, snap_cmp), (long long)lsnap_cmp, (long long)lsnap_ok, rate(lsnap_ok, lsnap_cmp),
                 rate(tsnap_ok, snap_cmp), rate(tlsnap_ok, lsnap_cmp));
    std::fclose(out);
    std::filesystem::rename(tape_tmp, tape_path);
    std::filesystem::rename(day_tmp, day_path);
    std::fprintf(stderr, "[limit_tape_dump] %s %s: events=%zu A=%lld F=%lld C=%lld X=%lld tol1s=%.4f/%.4f\n",
                 code.c_str(), date.c_str(), ev.size(), (long long)n_A, (long long)n_F, (long long)n_C,
                 (long long)n_X, rate(tsnap_ok, snap_cmp), rate(tlsnap_ok, lsnap_cmp));
    return 0;
}
