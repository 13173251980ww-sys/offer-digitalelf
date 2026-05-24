declare module 'virtual:obsidian-vault' {
  interface VaultNote {
    id: string
    title: string
    folder: string
    content: string
    links: string[]
  }

  interface GraphLink {
    source: string
    target: string
  }

  interface VaultData {
    notes: VaultNote[]
    graph: {
      nodes: { id: string; name: string }[]
      links: GraphLink[]
    }
    images: Record<string, string>
    error: string | null
  }

  const data: VaultData
  export default data
}

interface ElectronAPI {
  config: {
    get: (key: string) => Promise<any>
    set: (key: string, value: any) => Promise<void>
    getAll: () => Promise<Record<string, any>>
  }
  service: {
    restartFastAPI: () => Promise<{ success: boolean; error?: string }>
  }
  obsidian: {
    readVault: (vaultPath?: string) => Promise<import('virtual:obsidian-vault').VaultData>
  }
  onBackendStatus: (callback: (data: { status: string; message: string; progress: number }) => void) => () => void
  platform: string
}

declare global {
  interface Window {
    electronAPI?: ElectronAPI
  }
}

export {}
