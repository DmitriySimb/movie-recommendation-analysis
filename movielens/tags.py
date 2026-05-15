from collections import Counter


class Tags:
    def __init__(self, path_to_the_file, data_size):
        self.file_path = path_to_the_file
        self.data_size = data_size

        self._tag_index = None
        self._movie_index = None
        self._user_index = None

        self.tag_data = self._read_tags_data()

    @staticmethod
    def safe_execute(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                print(e)

        return wrapper

    @safe_execute
    def _read_tags_data(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                header = file.readline()

                if len(header.split(",")) != 4:
                    raise ValueError("Wrong csv structure!")

                data = []

                for _ in range(self.data_size):
                    row = file.readline().strip()
                    if not row:
                        break

                    user_id, movie_id, tag, timestamp = row.split(",")
                    data.append(
                        {
                            "user_id": user_id,
                            "movie_id": movie_id,
                            "tag": tag,
                            "timestamp": timestamp,
                        }
                    )
            return data
        except FileNotFoundError:
            print(f"File {self.file_path} not exist!")

    @safe_execute
    def _build_index(self, index_mode="tag"):
        if index_mode not in ["tag", "user", "movie"]:
            raise ValueError("Wrong index mode")

        index = {}
        if index_mode == "tag":
            main_key = "tag"
            inner_key = "movie_id"
            other_keys = ("user_id", "timestamp")

        elif index_mode == "user":
            main_key = "user_id"
            inner_key = "movie_id"
            other_keys = ("tag", "timestamp")

        else:
            main_key = "movie_id"
            inner_key = "user_id"
            other_keys = ("tag", "timestamp")

        for data_line in self.tag_data:
            main_value = data_line[main_key]
            if main_value not in index:
                index[main_value] = {}

            inner_value = data_line[inner_key]
            if inner_value not in index[main_value]:
                index[main_value][inner_value] = []

            index[main_value][inner_value].append(
                (
                    data_line[other_keys[0]],
                    data_line[other_keys[1]],
                )
            )

        if index_mode == "tag":
            self._tag_index = index
        elif index_mode == "user":
            self._user_index = index
        else:
            self._movie_index = index

        return index

    @safe_execute
    def _ensure_index_built(index_mode):
        def decorator(func):
            def wrapper(self, *args, **kwargs):
                if not getattr(self, f"_{index_mode}_index"):
                    self._build_index(index_mode)
                return func(self, *args, **kwargs)

            return wrapper

        return decorator

    @safe_execute
    @_ensure_index_built("tag")
    def most_words(self, n):
        word_numbers = list(map(lambda x: len(x.split(" ")), self._tag_index))
        big_tags = dict(
            sorted(
                zip(self._tag_index, word_numbers),
                key=lambda x: x[1],
                reverse=True,
            )[:n]
        )
        return big_tags

    @safe_execute
    @_ensure_index_built("tag")
    def longest(self, n):
        char_numbers = list(map(len, self._tag_index))
        big_tags = dict(
            sorted(
                zip(self._tag_index, char_numbers),
                key=lambda x: x[1],
                reverse=True,
            )[:n]
        )
        return list(big_tags)

    @safe_execute
    @_ensure_index_built("tag")
    def most_words_and_longest(self, n):
        big_tags = list(set(self.most_words(n)) & set(self.longest(n)))
        return big_tags

    @safe_execute
    @_ensure_index_built("tag")
    def most_popular(self, n):
        counter = Counter()
        for tag, movies in self._tag_index.items():
            counter[tag] = sum(len(users) for users in movies.values())

        return dict(counter.most_common(n))

    @safe_execute
    @_ensure_index_built("tag")
    def tags_with(self, word):
        tags_with_word = sorted(
            list(filter(lambda x: word in x.split(" "), list(self._tag_index)))
        )
        return tags_with_word

    @safe_execute
    @_ensure_index_built("user")
    def most_active_users(self, n):
        counter = Counter()
        for user, movies in self._user_index.items():
            counter[user] = sum(len(tags) for tags in movies.values())
        return dict(counter.most_common(n))

    @safe_execute
    @_ensure_index_built("user")
    def jaccard_users_by_movies(self, user1_id, user2_id):
        if user1_id not in self._user_index or user2_id not in self._user_index:
            return 0

        movies1 = set(self._user_index[user1_id].keys())
        movies2 = set(self._user_index[user2_id].keys())

        intersection = len(movies1 & movies2)
        union = len(movies1 | movies2)

        if union == 0:
            return 0

        return intersection / union

    @safe_execute
    @_ensure_index_built("user")
    def max_jaccard_pair(self, movie_numb_thrshld=1):
        max_jaccard = 0
        max_pair = (None, None)
        all_users = list(self._user_index.keys())

        for i, user1 in enumerate(all_users):
            for _, user2 in enumerate(all_users[i + 1 :], start=i + 1):
                user1_movies_numb = len(self._user_index[user1])
                user2_movies_numb = len(self._user_index[user2])

                if (
                    user1_movies_numb >= movie_numb_thrshld
                    and user2_movies_numb >= movie_numb_thrshld
                ):
                    jaccard_val = self.jaccard_users_by_movies(user1, user2)
                    if jaccard_val > max_jaccard:
                        max_jaccard = jaccard_val
                        max_pair = (user1, user2)

        return (*max_pair, max_jaccard)
