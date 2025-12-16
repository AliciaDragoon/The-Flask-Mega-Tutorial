# 将所有与 Elasticsearch 索引交互的代码都写在一个 app/search.py 模块中。这样做的目的是将所有 Elasticsearch 相关的代码都集中在这个模块里。
# 应用程序的其他部分将通过这个新模块中的函数来访问索引，而不会直接与 Elasticsearch 交互。
# 如果有一天决定不再使用 Elasticsearch，想换用其他搜索引擎，只需要重写这个模块中的函数，应用程序就能像以前一样继续运行。
from flask import current_app


# 这些函数都首先检查 app.elasticsearch 是否为 None ，如果是，则直接返回而不执行任何操作。这样，当 Elasticsearch 服务器未配置时，应用程序可以继续运行，不提供搜索功能，也不会产生任何错误。
# 这主要是为了方便开发或运行单元测试。
def add_to_index(index, model):
    # add_to_index() 函数利用模型中添加的 __searchable__ 类变量来构建待插入索引的文档。需要注意的是，Elasticsearch 文档还需要一个唯一标识符。
    # 为此，使用的是 SQLAlchemy 模型的 id 字段，该字段同样具有唯一性。在 SQLAlchemy 和 Elasticsearch 中使用相同的 id 值有助于运行搜索，因为这允许链接两个数据库中的条目。
    # 此外，若尝试添加一个具有已存在 id 的条目，Elasticsearch 会用新条目替换旧条目，因此 add_to_index() 既可用于新对象，也可用于已修改的对象。
    if not current_app.elasticsearch:
        return
    payload = {}
    for field in model.__searchable__:
        payload[field] = getattr(model, field)
    current_app.elasticsearch.index(index=index, id=model.id, document=payload)


def remove_from_index(index, model):
    if not current_app.elasticsearch:
        return
    current_app.elasticsearch.delete(index=index, id=model.id)
    # elasticsearch.delete() 函数会删除存储在给定 id 下的文档。


def query_index(index, query, page, per_page):
    # ` query_index() ` 函数接收索引名称和要搜索的文本，以及分页控制参数，以便搜索结果可以像 Flask-SQLAlchemy 的结果一样进行分页。
    if not current_app.elasticsearch:
        return [], 0
    search = current_app.elasticsearch.search(
        index=index,
        query={"multi_match": {"query": query, "fields": ["*"]}},
        # 使用` multi_match ` 查询类型可以跨多个字段进行搜索。通过传递字段名 ` * `， Elasticsearch 可以在所有已索引的字段中查找。这有助于使该函数通用化，因为不同的模型在索引中可能具有不同的字段名。
        from_=(page - 1) * per_page,
        size=per_page,
        # ` from_ `和` size `参数控制需要返回整个结果集中的哪一部分子集。Elasticsearch 没有提供像 Flask-SQLAlchemy 那样方便的` Pagination `对象，因此必须进行分页计算来得出` from `值。
    )
    ids = [
        int(hit["_id"]) for hit in search["hits"]["hits"]
    ]  # 使用列表推导式从 Elasticsearch 提供的更庞大的结果列表中提取` id `值。
    return ids, search["hits"]["total"]["value"]
    # ` query_index() `函数中的` return `语句它返回两个值：第一个是搜索结果对应的` id `元素列表；
    # 第二个返回值是结果总数。两者都从` es.search() `函数返回的 Python 字典中获取
