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
