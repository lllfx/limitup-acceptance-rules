"""Hand-built tapes with known answers."""
import pandas as pd

from limit_tape import TAPE_COLS, check_tape, from_ms, simulate_fill, to_ms

U = 110000


def tape(rows):
    return pd.DataFrame(rows, columns=TAPE_COLS)


def day(first_seq, close=U):
    return {"upper": U, "close_px": close, "first_seal_seq": first_seq}


assert from_ms(to_ms(93059990) + 10) == 93100000 and from_ms(to_ms(145959450)) == 145959450

# 1: order 10 (1000) seals at 10:00:00.000, order 20 (500) joins 5 ms later, order 30 (300) joins at +100 ms.
#    A sell fills 10 fully, then 20 fully, then 200 of order 30.
t1 = tape([
    [10, 100000000, "A", 10, 1000, "", 1000, 1000, 0, 0],
    [20, 100000005, "A", 20, 500, "", 500, 1500, 0, 0],
    [30, 100000100, "A", 30, 300, "", 300, 1800, 0, 0],
    [41, 100500000, "F", 10, 1000, "S", 0, 800, 0, 0],
    [42, 100500000, "F", 20, 500, "S", 0, 300, 0, 0],
    [43, 100500000, "F", 30, 200, "S", 100, 100, 0, 0],
])
assert check_tape(t1, day(10)) == []
r = simulate_fill(t1, 100000000, 10)        # arrives after 10 and 20, before 30
assert (r["front_qty"], r["filled"], r["fill_kind"], r["fill_time"]) == (1500, 1, "behind_filled", 100500000), r
r = simulate_fill(t1, 100000000, 1000)      # arrives after 30: nobody behind is filled
assert (r["front_qty"], r["filled"]) == (1800, 0), r

# 2: cancels ahead help, the board then opens with an ask left
t2 = tape([
    [10, 100000000, "A", 10, 1000, "", 1000, 1000, 0, 0],
    [50, 100100000, "C", 10, 600, "", 400, 400, 0, 0],
    [61, 100200000, "F", 10, 400, "S", 0, 0, U, 5000],
])
assert check_tape(t2, day(10, close=U - 100)) == []
r = simulate_fill(t2, 100000000, 50, "r3")
assert (r["filled"], r["fill_kind"]) == (1, "board_opened"), r
r = simulate_fill(t2, 100000000, 50)        # r4 makes no claim from the ask of the emptying row
assert (r["filled"], r["fill_time"], r["fill_kind"]) == (-1, 0, "undetermined_after_queue_empty"), r

# 3: the queue is emptied by a cancel and no ask is left: reported, not a fill
t3 = tape([[10, 100000000, "A", 10, 1000, "", 1000, 1000, 0, 0], [50, 100100000, "C", 10, 1000, "", 0, 0, 0, 0]])
r = simulate_fill(t3, 100000000, 50, "r3")
assert (r["filled"], r["fill_kind"]) == (0, "emptied_without_ask"), r
r = simulate_fill(t3, 100000000, 50)
assert (r["filled"], r["fill_kind"]) == (-1, "undetermined_after_queue_empty"), r

# 4: the board is already open on arrival
r = simulate_fill(t3, 100000000, 200000)
assert (r["relation"], r["filled"], r["fill_kind"]) == ("open_at_arrival", -1, "undetermined"), r

# 5: an aggressive buy at the limit (aggr B) behind us is not evidence of a fill; arrival inside lunch moves to 13:00
t5 = tape([
    [10, 112959990, "A", 10, 1000, "", 1000, 1000, 0, 0],
    [70, 130000010, "A", 70, 300, "", 300, 1300, 0, 0],
    [71, 130000010, "F", 70, 100, "B", 200, 1200, 0, 0],
])
r = simulate_fill(t5, 112959990, 50)
assert (r["arrival_time"], r["front_qty"], r["filled"]) == (130000000, 1000, 0), r

# 6: checks catch a wrong queue total and a wrong first seal
bad = t1.copy(); bad.loc[3, "limit_bid_qty"] = 900
assert check_tape(bad, day(10)) and check_tape(t1, day(20))
# 7: the closing call clears below the limit (X rows): the whole queue, including our order, trades at the close
t7 = tape([
    [10, 140000000, "A", 10, 1000, "", 1000, 1000, 0, 0],
    [20, 140000100, "A", 20, 500, "", 500, 1500, 0, 0],
    [90, 150000000, "X", 10, 1000, "S", 0, 500, 0, 0],
    [91, 150000000, "X", 20, 500, "S", 0, 0, 0, 0],
])
assert check_tape(t7, day(10, close=U - 300)) == []
r = simulate_fill(t7, 140000000, 50)
assert (r["front_qty"], r["filled"], r["fill_kind"], r["fill_time"]) == (1000, 1, "call_below_limit", 150000000), r

# 8: the opening call clears below the limit: X rows before 09:30 drain the pre-open queue; the seal comes later
t8 = tape([
    [5, 91600000, "A", 5, 800, "", 800, 800, 0, 0],
    [9, 92500000, "X", 5, 800, "S", 0, 0, 0, 0],
    [30, 100000000, "A", 30, 300, "", 300, 300, 0, 0],
])
assert check_tape(t8, day(30)) == []

# 9: checks catch an X row in continuous trading and an F row before its A row
bad9 = t7.copy(); bad9.loc[2, "time"] = 140500000; bad9.loc[3, "time"] = 140500000
assert "X row inside continuous trading" in check_tape(bad9, day(10, close=U - 300))
bad10 = tape([[10, 100000000, "F", 20, 100, "B", 0, 0, 0, 0], [20, 100000000, "A", 20, 100, "", 0, 0, 0, 0]])
assert "F/C/X row precedes the A row of its order" in check_tape(bad10, day(0))
# 11 (r3): a buy that takes the ask at the limit and is filled in full is not a seal while asks remain;
#          the seal is the row after which a queue is left and the ask side is empty
t11 = tape([
    [10, 101547610, "A", 10, 45700, "", 45700, 45700, U, 1623100],
    [11, 101547610, "F", 10, 45700, "B", 0, 0, U, 1577400],
    [20, 101600000, "A", 20, 2000000, "", 2000000, 2000000, U, 1577400],
    [21, 101600000, "F", 20, 1577400, "B", 422600, 422600, 0, 0],
    [30, 101600500, "A", 30, 900, "", 900, 423500, 0, 0],
])
assert check_tape(t11, day(21)) == []
assert any("first_seal_seq" in p for p in check_tape(t11, day(10)))
assert any("first_seal_seq" in p for p in check_tape(t11, day(20)))
r = simulate_fill(t11, 101600000, 10)
assert (r["front_qty"], r["relation"], r["filled"]) == (422600, "queued", 0), r
# 12 (r4): the production case. A sell of 1000 empties a queue of 500; the F row shows ask1 = 0 although 500
#          shares of the sell are still to rest. Neither a fill nor a non-fill may be claimed.
t12 = tape([
    [1, 100000000, "A", 1, 300, "", 300, 300, 0, 0],
    [2, 100000000, "A", 2, 200, "", 200, 500, 0, 0],
    [4, 100000500, "F", 1, 300, "S", 0, 200, 0, 0],
    [5, 100000500, "F", 2, 200, "S", 0, 0, 0, 0],
])
r = simulate_fill(t12, 100000000, 50)
assert (r["front_qty"], r["filled"], r["fill_kind"]) == (500, -1, "undetermined_after_queue_empty"), r
assert simulate_fill(t12, 100000000, 50, "r3")["filled"] == 0

# 13 (r4): one lot of passive fills behind us before the queue empties stays a certain fill, with its time
t13 = tape([
    [1, 100000000, "A", 1, 300, "", 300, 300, 0, 0],
    [3, 100000200, "A", 3, 400, "", 400, 700, 0, 0],
    [4, 100000500, "F", 1, 300, "S", 0, 400, 0, 0],
    [5, 100000500, "F", 3, 400, "S", 0, 0, 0, 0],
])
r = simulate_fill(t13, 100000000, 50)
assert (r["filled"], r["fill_kind"], r["fill_time"]) == (1, "behind_filled", 100000500), r

# 14 (r4): no emptying and no evidence: unchanged between r3 and r4
assert simulate_fill(t1, 100000000, 1000) == simulate_fill(t1, 100000000, 1000, "r3")
print("limit_tape: fill rules and checks OK")
