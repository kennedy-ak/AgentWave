"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Select } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Plus, Search, BookOpen, Edit, Trash2, RefreshCw } from "lucide-react"
import { KnowledgeBaseItem } from "@/types"

export default function KnowledgePage() {
  const [items, setItems] = useState<KnowledgeBaseItem[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState("")
  const [categoryFilter, setCategoryFilter] = useState("")
  const [showAddModal, setShowAddModal] = useState(false)
  const [editingItem, setEditingItem] = useState<KnowledgeBaseItem | null>(null)
  const [syncing, setSyncing] = useState<string | null>(null)

  const [formData, setFormData] = useState({
    title: "",
    content: "",
    category: "",
  })

  useEffect(() => {
    fetchItems()
  }, [categoryFilter])

  const fetchItems = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("access_token")
      const params = new URLSearchParams()
      if (categoryFilter) params.append("category", categoryFilter)

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/knowledge?${params}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setItems(data)
      }
    } catch (error) {
      console.error("Failed to fetch knowledge items:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    const token = localStorage.getItem("access_token")
    const url = editingItem
      ? `${process.env.NEXT_PUBLIC_API_URL}/api/knowledge/${editingItem.id}`
      : `${process.env.NEXT_PUBLIC_API_URL}/api/knowledge`

    const method = editingItem ? "PUT" : "POST"

    try {
      const response = await fetch(url, {
        method,
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(formData),
      })

      if (response.ok) {
        setShowAddModal(false)
        setEditingItem(null)
        setFormData({ title: "", content: "", category: "" })
        fetchItems()
      }
    } catch (error) {
      console.error("Failed to save knowledge item:", error)
    }
  }

  const handleSync = async (id: string) => {
    setSyncing(id)
    const token = localStorage.getItem("access_token")
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/knowledge/${id}/sync`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      })
      fetchItems()
    } catch (error) {
      console.error("Failed to sync item:", error)
    } finally {
      setSyncing(null)
    }
  }

  const handleEdit = (item: KnowledgeBaseItem) => {
    setEditingItem(item)
    setFormData({
      title: item.title,
      content: item.content,
      category: item.category || "",
    })
    setShowAddModal(true)
  }

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this item?")) return

    const token = localStorage.getItem("access_token")
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/knowledge/${id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      })
      fetchItems()
    } catch (error) {
      console.error("Failed to delete item:", error)
    }
  }

  const categories = Array.from(new Set(items.map((i) => i.category).filter(Boolean)))

  const filteredItems = items.filter(
    (item) =>
      (!search ||
        item.title.toLowerCase().includes(search.toLowerCase()) ||
        item.content.toLowerCase().includes(search.toLowerCase()))
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Knowledge Base</h1>
          <p className="text-muted-foreground">
            Manage information that the AI uses to answer customer questions.
          </p>
        </div>
        <Button onClick={() => setShowAddModal(true)}>
          <Plus className="mr-2 h-4 w-4" />
          Add Item
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search knowledge base..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-10"
              />
            </div>
            <Select value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
              <option value="">All Categories</option>
              {categories.map((cat) => (
                <option key={cat} value={cat || ""}>
                  {cat}
                </option>
              ))}
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Knowledge Items */}
      <Card>
        <CardHeader>
          <CardTitle>Knowledge Items ({filteredItems.length})</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8 text-muted-foreground">Loading...</div>
          ) : filteredItems.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              {search ? "No items found matching your search" : "No knowledge items yet. Add your first item!"}
            </div>
          ) : (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {filteredItems.map((item) => (
                <div key={item.id} className="rounded-lg border p-4 space-y-3">
                  <div className="flex items-start justify-between">
                    <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center">
                      <BookOpen className="h-5 w-5 text-primary" />
                    </div>
                    <div className="flex items-center gap-1">
                      {item.synced_at ? (
                        <Badge variant="outline" className="text-xs">
                          Synced
                        </Badge>
                      ) : (
                        <Badge variant="secondary" className="text-xs">
                          Not Synced
                        </Badge>
                      )}
                    </div>
                  </div>
                  <div>
                    <h3 className="font-medium">{item.title}</h3>
                    {item.category && (
                      <Badge variant="outline" className="mt-1 text-xs">
                        {item.category}
                      </Badge>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground line-clamp-3">
                    {item.content}
                  </p>
                  <div className="flex items-center gap-2 pt-2">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleSync(item.id)}
                      disabled={syncing === item.id}
                    >
                      <RefreshCw className={`h-4 w-4 ${syncing === item.id ? "animate-spin" : ""}`} />
                    </Button>
                    <Button variant="ghost" size="icon" onClick={() => handleEdit(item)}>
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="icon" onClick={() => handleDelete(item.id)}>
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Add/Edit Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-background/80 flex items-center justify-center z-50">
          <Card className="w-full max-w-lg max-h-[90vh] overflow-y-auto">
            <CardHeader>
              <CardTitle>{editingItem ? "Edit Item" : "Add New Item"}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="title">Title *</Label>
                <Input
                  id="title"
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                />
              </div>
              <div>
                <Label htmlFor="category">Category</Label>
                <Input
                  id="category"
                  value={formData.category}
                  onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  placeholder="e.g., Shipping, Returns, Products"
                />
              </div>
              <div>
                <Label htmlFor="content">Content *</Label>
                <Textarea
                  id="content"
                  value={formData.content}
                  onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                  rows={8}
                  placeholder="Enter the information that will be used by the AI to answer questions..."
                />
              </div>
              <div className="flex justify-end gap-2 pt-4">
                <Button variant="outline" onClick={() => setShowAddModal(false)}>
                  Cancel
                </Button>
                <Button onClick={handleSave} disabled={!formData.title || !formData.content}>
                  {editingItem ? "Update" : "Create"} Item
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
