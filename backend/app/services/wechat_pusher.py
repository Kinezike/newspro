"""Enterprise WeChat (企业微信) push notification service."""

import time

import httpx
from loguru import logger

from app.config import Settings, settings
from app.models.exit_signal import ExitSignal
from app.models.position import Position
from app.models.signal import Signal


class WechatPusher:
    """企业微信应用消息推送服务。

    通过企业微信应用消息接口推送轮动信号、出场警报和每日汇总。
    自动管理 access_token 的获取和刷新（2小时有效期）。
    """

    TOKEN_URL: str = "https://qyapi.weixin.qq.com/cgi-bin/gettoken"
    SEND_URL: str = "https://qyapi.weixin.qq.com/cgi-bin/message/send"
    TOKEN_EXPIRE_SECONDS: int = 7000  # Slightly less than 2 hours for safety

    def __init__(self, config: Settings | None = None) -> None:
        cfg = config or settings
        self.corp_id: str = cfg.WECHAT_CORP_ID
        self.agent_id: str = cfg.WECHAT_AGENT_ID
        self.secret: str = cfg.WECHAT_SECRET
        self._access_token: str | None = None
        self._token_expires_at: float = 0.0
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """获取或创建 HTTP 客户端。"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))
        return self._client

    async def close(self) -> None:
        """关闭 HTTP 客户端。"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def get_access_token(self) -> str:
        """获取或刷新企业微信 access_token。

        access_token 有效期为 2 小时，过期前自动刷新。

        Returns:
            有效的 access_token

        Raises:
            httpx.HTTPError: API 调用失败
        """
        # Return cached token if still valid
        if self._access_token and time.time() < self._token_expires_at:
            return self._access_token

        if not self.corp_id or not self.secret:
            logger.warning("[WechatPusher] 企微配置缺失，跳过 token 获取")
            return ""

        client = await self._get_client()
        response = await client.get(
            self.TOKEN_URL,
            params={"corpid": self.corp_id, "corpsecret": self.secret},
        )
        response.raise_for_status()
        data = response.json()

        if data.get("errcode") != 0:
            error_msg = data.get("errmsg", "unknown error")
            logger.error(f"[WechatPusher] 获取 token 失败: {error_msg}")
            raise RuntimeError(f"WeChat token error: {error_msg}")

        self._access_token = data["access_token"]
        self._token_expires_at = time.time() + self.TOKEN_EXPIRE_SECONDS
        logger.info("[WechatPusher] access_token 已刷新")
        return self._access_token  # type: ignore[return-value]

    async def send_message(self, content: str, msg_type: str = "markdown") -> bool:
        """发送企业微信应用消息。

        Args:
            content: 消息内容（markdown 或 text 格式）
            msg_type: 消息类型，"markdown" 或 "text"

        Returns:
            是否发送成功
        """
        if not self.corp_id:
            logger.debug("[WechatPusher] 企微未配置，跳过推送")
            return False

        try:
            token = await self.get_access_token()
            if not token:
                return False

            client = await self._get_client()

            body: dict = {
                "touser": "@all",
                "msgtype": msg_type,
                "agentid": int(self.agent_id) if self.agent_id else 0,
            }

            if msg_type == "markdown":
                body["markdown"] = {"content": content}
            else:
                body["text"] = {"content": content}

            response = await client.post(
                self.SEND_URL,
                params={"access_token": token},
                json=body,
            )
            response.raise_for_status()
            data = response.json()

            if data.get("errcode") != 0:
                logger.error(f"[WechatPusher] 发送失败: {data.get('errmsg')}")
                return False

            logger.info("[WechatPusher] 消息发送成功")
            return True

        except Exception as e:
            logger.error(f"[WechatPusher] 推送异常: {e}")
            return False

    async def push_signal_alert(self, signal: Signal, sector_name: str) -> bool:
        """推送轮动信号警报。

        Args:
            signal: 信号对象
            sector_name: 板块名称

        Returns:
            是否发送成功
        """
        content = (
            f"## 🔔 板块轮动信号\n\n"
            f"**板块**：{sector_name}\n"
            f"**综合得分**：{signal.composite_score:.1f}\n"
            f"**信号类型**：{signal.signal_type or '未知'}\n"
            f"**共振状态**：{'✅ 三维共振' if signal.is_resonance else '❌ 非共振'}\n\n"
            f"---\n"
            f"📊 **三层得分明细**\n"
            f"- 政策层：{signal.policy_score:.1f}/100\n"
            f"- 资金层：{signal.fund_score:.1f}/100\n"
            f"- 技术层：{signal.tech_score:.1f}/100\n\n"
            f"> 建议关注该板块对应 ETF 的入场机会"
        )
        return await self.send_message(content)

    async def push_exit_alert(self, position: Position, exit_signal: ExitSignal) -> bool:
        """推送出场警报。

        Args:
            position: 持仓对象
            exit_signal: 出场信号对象

        Returns:
            是否发送成功
        """
        # Calculate P&L
        entry = position.entry_price
        current = position.current_price or entry
        pnl_pct = ((current - entry) / entry * 100) if entry > 0 else 0.0
        pnl_emoji = "📈" if pnl_pct >= 0 else "📉"

        exit_type_map = {
            "take_profit": "🟢 跟踪止盈",
            "stop_loss": "🔴 固定止损",
            "reversal": "🟡 信号反转",
            "time_stop": "⚪ 时间止损",
        }
        exit_label = exit_type_map.get(exit_signal.signal_type, exit_signal.signal_type)

        content = (
            f"## ⚠️ 出场信号触发\n\n"
            f"**ETF**：{position.etf_code} ({position.etf_name or ''})\n"
            f"**触发类型**：{exit_label}\n"
            f"**入场价**：{entry:.3f}\n"
            f"**当前价**：{current:.3f}\n"
            f"**盈亏**：{pnl_emoji} {pnl_pct:.2f}%\n\n"
            f"---\n"
            f"📝 **详情**：{exit_signal.description or '无'}\n\n"
            f"> 请及时处理该持仓"
        )
        return await self.send_message(content)

    async def push_daily_summary(self, top_signals: list[Signal]) -> bool:
        """每日收盘汇总推送。

        Args:
            top_signals: 综合得分最高的信号列表

        Returns:
            是否发送成功
        """
        if not top_signals:
            content = (
                f"## 📋 每日板块轮动汇总\n\n"
                f"今日无有效信号产生。\n"
            )
            return await self.send_message(content)

        lines = [f"## 📋 每日板块轮动汇总\n"]
        lines.append(f"**日期**：{top_signals[0].trade_date}\n")
        lines.append(f"**Top {len(top_signals)} 板块信号**：\n\n")

        for i, sig in enumerate(top_signals[:5], 1):
            sector = getattr(sig, "sector", None)
            name = sector.sector_name if sector else f"板块#{sig.sector_id}"
            resonance_tag = " 🔥共振" if sig.is_resonance else ""
            lines.append(
                f"{i}. **{name}** — 综合 {sig.composite_score:.1f}"
                f" (政策{sig.policy_score:.0f}/资金{sig.fund_score:.0f}/技术{sig.tech_score:.0f})"
                f"{resonance_tag}\n"
            )

        lines.append(f"\n> 以上为系统自动计算结果，仅供参考")
        content = "".join(lines)
        return await self.send_message(content)


# Global singleton
wechat_pusher = WechatPusher()
