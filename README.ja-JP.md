# Dot Assistant

**言語:** [English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja-JP.md)

[貢献ガイド](CONTRIBUTING.md) | [サポート](SUPPORT.md) | [セキュリティ](SECURITY.md)

![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-6B46C1?style=for-the-badge)
![Codex Skill](https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-2563EB?style=for-the-badge)
![MCP Ready](https://img.shields.io/badge/MCP-Ready-7C3AED?style=for-the-badge)
![License: MIT](https://img.shields.io/badge/License-MIT-16A34A?style=for-the-badge)

普段使っている AI エージェントで、自分の Dot デバイスや組織のデバイスソフトウェアを管理できます。

📚 **公式ドキュメント**: [https://dot.mindreset.tech/docs/service/open/connect-your-agent](https://dot.mindreset.tech/docs/service/open/connect-your-agent)

## AI エージェントと連携する

[Dot Assistant セットアップガイド](https://dot.mindreset.tech/docs/service/open/assistant-setup)に沿って、リモート MCP と必要な認証方式に対応する AI エージェントを接続します。自分のデバイスには個人用 OAuth クライアントを、組織のデバイスソフトウェアには組織用 OAuth クライアントを使います。クライアントがローカルのヘッダーヘルパーを使う場合や、パソコンからデバイスソフトウェアをアップロードする場合は、[クローンしたリポジトリからヘルパーをインストールします](docs/mcp-configs.md#install-the-local-helper)。

## Dot Assistant とは？

Dot Assistant を使用すると、以下のことができます：

- **Dot について質問する**：公式ドキュメントから回答や手順を確認できます。
- **デバイスコンテンツの制御**: Dot. デバイスにテキスト、画像、Canvas API レイアウトなどのコンテンツを表示
- **定時コンテンツの更新**: Text、Image、Canvas API の内容を固定リストに送り、設定した表示時刻を維持
- **Canvas レイアウトの設計**: 専用の Canvas designer skill で `windowData` カード、ダッシュボード、リスト、条件、フォーマットを作成
- **API コンテンツの命名**: テキスト、画像、Canvas API の内容にタスク別名を設定して一覧で見分けやすくする
- **デバイス状態の確認**: デバイスのバッテリー、WiFi 信号、現在の表示内容のリアルタイム情報を取得
- **デバイスの管理**: デバイスの一覧表示、デバイス ID の取得、コンテンツの切り替え
- **組織のデバイスソフトウェアを管理**: プロジェクトやバージョンを確認し、下書きをアップロードして、テスト版の公開や正式版の審査申請を行う

このリポジトリは役割を分けています：

- [`dot-docs`](skills/dot-docs/SKILL.md)：公式ドキュメントの検索と手順案内
- `dot-device-openapi`: デバイス操作と API ガイド
- `dot-canvas-designer`: Canvas API `windowData` の設計とレイアウトガイド
- `dot-openapi`: 古いインストール向けの互換入口
- `dot_assistant`: リモート MCP 用のローカル OAuth・アップロードヘルパー

## 製品資料と画面デザイン

| 製品 | 入口 |
| --- | --- |
| Read Pico | [製品ドキュメント](https://dot.mindreset.tech/docs/read_0)、[ハードウェア資料](https://github.com/MindReset/dot_open_platform/tree/main/devices/read_0)、[公式サンプルファームウェア](https://github.com/MindReset/read_pico_firmware) |
| Rand/0 | [製品ドキュメント](https://dot.mindreset.tech/docs/rand_0)、[ローカル表示モードとブラウザーサンプル](https://github.com/MindReset/dot_open_platform/tree/main/capabilities/rand_0_display_mode) |

[製品ガイド](skills/dot-device-openapi/references/products.md)にハードウェアと接続方法をまとめています。Read Pico のファームウェア開発と Rand/0 のローカル表示モードは、Dot クラウド API の対応を意味しません。クラウド上のデバイスを操作するには認証情報が必要です。

Canvas デザインスキルには[コンテンツ設計](skills/dot-canvas-designer/references/content-design.md)と[電子ペーパーのレイアウト](skills/dot-canvas-designer/references/display-design.md)を追加しています。情報の優先順位、文字、画像、多言語、空データや古いデータの表示を扱います。

## Agent Skill のインストール

### Marketplace からプラグインをインストールする

Marketplace に対応するクライアントでは、この GitHub リポジトリをソースに指定できます。Codex では、ソースを追加してからプラグインをインストールします。

```bash
codex plugin marketplace add https://github.com/MindReset/dot_assistant.git
codex plugin add dot-assistant@mindreset-dot-assistant
```

インストール後、新しい Codex セッションを開くとプラグインの Agent Skills が読み込まれます。

### クローンしたリポジトリから Agent Skills をインストールする

Marketplace がなく、ローカルの Agent Skills に対応するクライアントでは、リポジトリをクローンし、`skills/` から必要なスキルを読み込みます。以下は `~/.agents/skills` を使う例です。別のディレクトリを使う場合は、クライアントの手順に沿ってインストールしてください。

```bash
git clone https://github.com/MindReset/dot_assistant.git
cd dot_assistant
mkdir -p ~/.agents/skills
ln -sfn "$PWD/skills/dot-docs" ~/.agents/skills/dot-docs
ln -sfn "$PWD/skills/dot-device-openapi" ~/.agents/skills/dot-device-openapi
ln -sfn "$PWD/skills/dot-canvas-designer" ~/.agents/skills/dot-canvas-designer
```

インストール後、エージェントを再起動してください。

## OpenAPI クイックスタート

1. **API キーの取得**: [公式ドキュメント](https://dot.mindreset.tech/docs/service/open/get_api) を参照
2. **デバイス ID の取得**: [公式ドキュメント](https://dot.mindreset.tech/docs/service/open/personal/manage-device/get_device_id) を参照
3. **API の使用開始**: [Device API Reference](skills/dot-device-openapi/references/api_reference.md) でエンドポイントを確認し、[Canvas windowData Reference](skills/dot-canvas-designer/references/windowdata.md) で Canvas レイアウトを確認

## エージェントとの互換性

リモート MCP の接続要件、Agent Skill の追加方法、OpenAPI 連携は [エージェントのサポート](docs/agent-support.md)をご覧ください。

## API 概要

| エンドポイント                                     | メソッド | 説明                       |
| -------------------------------------------------- | -------- | -------------------------- |
| `/api/authV2/open/devices`                         | GET      | すべてのデバイスを一覧表示 |
| `/api/authV2/open/timezones`                       | GET      | 対応タイムゾーンを一覧表示 |
| `/api/authV2/open/device/:deviceId/status`         | GET      | デバイス状態を取得         |
| `/api/authV2/open/device/:deviceId/settings`       | GET      | デバイス設定を取得         |
| `/api/authV2/open/device/:deviceId/settings`       | POST     | デバイス設定を更新         |
| `/api/authV2/open/device/:deviceId/next`           | POST     | 次のコンテンツに切り替え   |
| `/api/authV2/open/device/:deviceId/text`           | POST     | テキストコンテンツを表示   |
| `/api/authV2/open/device/:deviceId/image`          | POST     | 画像コンテンツを表示       |
| `/api/authV2/open/device/:deviceId/canvas`         | POST     | Canvas コンテンツを表示    |
| `/api/authV2/open/device/:deviceId/tasks/:taskType` | GET      | デバイスのコンテンツ一覧を取得   |

## リソース

- [Device API Reference](skills/dot-device-openapi/references/api_reference.md) - デバイス操作とエンドポイント
- [Canvas windowData Reference](skills/dot-canvas-designer/references/windowdata.md) - Canvas レイアウト設計ルール
- [Canvas Examples](skills/dot-canvas-designer/references/examples.md) - Canvas payload 例
- [認証ガイド](skills/dot-device-openapi/references/authentication.md) - リクエストの認証方法

## メンテナンスメモ

このリポジトリは、Dot. デバイス操作と Canvas 設計のための公開ユーザー向け skill package です。Dot Web の API 挙動を変更した場合は、次の項目も同期してください：

- `openapi/dot-openapi.yaml`：OpenAPI 互換 agent と GPT Actions 向け
- `skills/dot-device-openapi`：デバイス操作とエンドポイント説明
- `skills/dot-canvas-designer`：Canvas API payload 設計ルール
- `plugins/dot-assistant`：Codex plugin パッケージ内容
- `dot_web_docs` の Dot Web 公開ドキュメント

内部専用の Studio V2 実装、MongoDB migration、レンダー調査手順は `dot_internal_skill` に置き、この公開 package には含めないでください。

## ライセンス

MIT ライセンス - 詳細は [LICENSE](./LICENSE) を参照してください。
