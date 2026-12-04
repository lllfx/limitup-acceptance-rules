#pragma once

// 回测数据层：读取 wind bin_data(orders/deals/snapshots.bin) 并映射成合成引擎消费的
// TORA lev2 字段。布局/映射与 tools/parquet_to_replay.py 及
// src/test/market_dispatch/parquet_replay_records.h 严格一致（已核对 wind bin 符合）。
// 价格标度=分(×100)，时间=HHMMSSmmm，order 方向编码在 OrderType。
// TODO(dedup): 与 test/market_dispatch/parquet_replay_records.h 的结构定义重复，后续合并到此处。

#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>

#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

namespace backtest {

#pragma pack(push, 1)

struct PqOrderRow {
    int64_t BizIndex;
    int64_t Channel;
    int64_t DBOrderID;
    int64_t LastPrice;
    int64_t OrderID;
    int64_t OrderTime;
    int64_t OrderType;
    int64_t Price;
    int64_t SecuCode;
    int64_t TradingDay;
    double  Volume;
    int64_t SyntheticRecvMonoNs;  // mini-LOB causal-reconstruction recv timestamp; 0 if absent
};
static_assert(sizeof(PqOrderRow) == 96, "PqOrderRow layout drift");

struct PqDealRow {
    int32_t BizIndex;
    int32_t BuyID;
    int32_t Channel;
    int32_t DealID;
    int32_t DealTime;
    int32_t Price;
    int32_t SecuCode;
    int32_t SellID;
    int8_t  Side;
    int32_t TradingDay;
    float   Volume;
    int64_t SyntheticRecvMonoNs;  // mini-LOB causal-reconstruction recv timestamp; 0 if absent
};
static_assert(sizeof(PqDealRow) == 49, "PqDealRow layout drift");

struct PqSnapshotRow {
    float   AskOrder1;  float   AskOrder10; float   AskOrder2;
    float   AskOrder3;  float   AskOrder4;  float   AskOrder5;
    float   AskOrder6;  float   AskOrder7;  float   AskOrder8;
    float   AskOrder9;
    int32_t AskPrice1;  int32_t AskPrice10; int32_t AskPrice2;
    int32_t AskPrice3;  int32_t AskPrice4;  int32_t AskPrice5;
    int32_t AskPrice6;  int32_t AskPrice7;  int32_t AskPrice8;
    int32_t AskPrice9;
    float   AskVolume1; float   AskVolume10; float   AskVolume2;
    float   AskVolume3; float   AskVolume4;  float   AskVolume5;
    float   AskVolume6; float   AskVolume7;  float   AskVolume8;
    float   AskVolume9;
    float   BidOrder1;  float   BidOrder10; float   BidOrder2;
    float   BidOrder3;  float   BidOrder4;  float   BidOrder5;
    float   BidOrder6;  float   BidOrder7;  float   BidOrder8;
    float   BidOrder9;
    int32_t BidPrice1;  int32_t BidPrice10; int32_t BidPrice2;
    int32_t BidPrice3;  int32_t BidPrice4;  int32_t BidPrice5;
    int32_t BidPrice6;  int32_t BidPrice7;  int32_t BidPrice8;
    int32_t BidPrice9;
    float   BidVolume1; float   BidVolume10; float   BidVolume2;
    float   BidVolume3; float   BidVolume4;  float   BidVolume5;
    float   BidVolume6; float   BidVolume7;  float   BidVolume8;
    float   BidVolume9;
    float   DealNum;
    int32_t Price;
    int32_t SecuCode;
    int32_t TickTime;
    int32_t TickTimeDiff;
    double  TotalAskVolume;
    double  TotalBidVolume;
    double  TotalDealNum;
    double  TotalTurnover;
    double  TotalVolume;
    int32_t TradingDay;
    float   Turnover;
    float   Volume;
    float   WeightAskPrice;
    float   WeightBidPrice;
};
static_assert(sizeof(PqSnapshotRow) == 320, "PqSnapshotRow layout drift");

struct PqCapturedMarketSnapshotRow {
    int64_t RecvMonoNs;
    int64_t DataTimeStamp;
    int32_t SecurityID;
    int8_t  ExchangeID;
    double  PreClosePrice;
    double  LastPrice;
    double  BidPrice1;
    int64_t BidVolume1;
    double  AskPrice1;
    int64_t AskVolume1;
    double  UpperLimitPrice;
    int64_t TotalVolumeTrade;
    int64_t NumTrades;
};
static_assert(sizeof(PqCapturedMarketSnapshotRow) == 93,
              "PqCapturedMarketSnapshotRow layout drift");

#pragma pack(pop)

class MappedFile {
public:
    void *base{nullptr};
    size_t size{0};
    int fd{-1};

    void open(const std::string &path) {
        fd = ::open(path.c_str(), O_RDONLY);
        if (fd < 0) {
            throw std::runtime_error("open failed: " + path);
        }
        struct stat st {};
        if (::fstat(fd, &st) != 0) {
            throw std::runtime_error("fstat failed: " + path);
        }
        size = static_cast<size_t>(st.st_size);
        if (size == 0) {
            base = nullptr;
            return;
        }
        base = ::mmap(nullptr, size, PROT_READ, MAP_PRIVATE, fd, 0);
        if (base == MAP_FAILED) {
            throw std::runtime_error("mmap failed: " + path);
        }
    }

    ~MappedFile() {
        if (base != nullptr && base != MAP_FAILED) {
            ::munmap(base, size);
        }
        if (fd >= 0) {
            ::close(fd);
        }
    }
};

inline std::string format_security_id(int secu_code) {
    char buf[8];
    std::snprintf(buf, sizeof(buf), "%06d", secu_code);
    return std::string(buf);
}

}  // namespace backtest
